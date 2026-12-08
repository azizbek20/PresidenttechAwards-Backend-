package com.eyedetect.ai.upload

import android.content.Context
import androidx.work.CoroutineWorker
import androidx.work.WorkerParameters
import com.eyedetect.ai.data.ApiClient
import com.eyedetect.ai.data.PredictFailedException
import com.eyedetect.ai.data.PredictTimeoutException
import com.eyedetect.ai.data.predictAndAwait
import com.eyedetect.ai.data.history.ScreeningHistoryRepository
import com.eyedetect.ai.data.upload.PendingUploadEntity
import com.eyedetect.ai.data.upload.PendingUploadRepository
import com.eyedetect.ai.eyecare.NotificationHelper
import com.eyedetect.ai.vision.BitmapLoader
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import io.ktor.client.plugins.ServerResponseException
import java.io.File
import java.io.IOException

/**
 * [UploadScheduler]dan `NetworkType.CONNECTED` cheklovi bilan rejalashtiriladi — shu sababli
 * faqat internet bor paytda ishga tushadi. Navbatdagi rasmni [predictAndAwait] orqali yuboradi
 * (`ScreeningViewModel.doRequest()` bilan bir xil mantiq, faqat progress kuzatuvisiz —
 * fon vazifasida ko'rsatiladigan UI yo'q).
 *
 * Qayta urinish siyosati: tarmoq xatosi ([IOException] — ulanish yo'q/timeout), 5xx server
 * xatosi, natija kutish vaqti tugashi yoki backend vazifasining `FAILURE` holati bo'lsa [androidx.work.ListenableWorker.Result.retry] (WorkManager eksponensial orqaga
 * chekinish bilan avtomatik qayta chaqiradi). Boshqa xatolar (masalan 4xx — noto'g'ri rasm
 * formati) qayta urinish bilan tuzalmaydi, shu sababli yozuv `failed = true` bilan belgilanadi
 * (o'chirilmaydi — foydalanuvchi Tarix ekranidan qo'lda qayta urinishi yoki bekor qilishi mumkin).
 */
class UploadWorker(
    context: Context,
    params: WorkerParameters,
) : CoroutineWorker(context, params) {

    override suspend fun doWork(): Result {
        val id = inputData.getLong(KEY_PENDING_ID, -1L)
        if (id < 0) return Result.failure()

        val pendingRepo = PendingUploadRepository(applicationContext)
        val entry = pendingRepo.get(id) ?: return Result.success() // allaqachon bekor qilingan/o'chirilgan

        val file = File(entry.filePath)
        if (!file.exists()) {
            pendingRepo.delete(entry)
            return Result.failure()
        }

        return try {
            val uploadBytes = withContext(Dispatchers.IO) {
                val rawBytes = file.readBytes()
                BitmapLoader.compressForUpload(rawBytes) ?: rawBytes
            }
            // Qayta urinishda xuddi shu baytlar qayta yuboriladi — backend ularni
            // content-hash bo'yicha taniydi va ikkinchi tekshiruv yaratmaydi (C14).
            val result = ApiClient.service.predictAndAwait(
                uploadBytes,
                file.name,
                entry.patientId,
                entry.eye,
                clientRequestId = entry.clientRequestId,
            )

            runCatching { ScreeningHistoryRepository(applicationContext).saveResult(result, heuristic = null) }
            pendingRepo.delete(entry)
            NotificationHelper.showUploadSuccess(applicationContext, entry.patientId)
            Result.success()
        } catch (e: CancellationException) {
            // WorkManager cancels this coroutine when constraints are lost mid-upload
            // (e.g. the network drops) or the work is explicitly stopped — cooperative
            // cancellation, not a real failure. `catch (e: Exception)` below also
            // matches CancellationException (it IS a RuntimeException), which used to
            // route a benign cancellation into onPermanentFailure: marking the pending
            // upload `failed = true` and firing an "upload failed" notification for
            // something that never actually failed. Rethrow so structured concurrency's
            // own cancellation handling applies, per kotlinx.coroutines convention.
            throw e
        } catch (e: Exception) {
            if (isRetryable(e) && runAttemptCount < MAX_ATTEMPTS) {
                Result.retry()
            } else {
                onPermanentFailure(pendingRepo, entry)
                Result.failure()
            }
        }
    }

    private suspend fun onPermanentFailure(pendingRepo: PendingUploadRepository, entry: PendingUploadEntity) {
        pendingRepo.markFailed(entry.id)
        NotificationHelper.showUploadFailed(applicationContext)
    }

    private fun isRetryable(e: Exception): Boolean =
        e is IOException ||
            e is ServerResponseException ||
            e is PredictTimeoutException ||
            e is PredictFailedException

    companion object {
        const val KEY_PENDING_ID = "pending_upload_id"
        private const val MAX_ATTEMPTS = 8
    }
}
