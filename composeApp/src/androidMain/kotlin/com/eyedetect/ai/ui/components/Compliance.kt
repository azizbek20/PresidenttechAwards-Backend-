package com.eyedetect.ai.ui.components

import android.app.Activity
import android.content.ActivityNotFoundException
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.widget.Toast
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.RadioButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.window.DialogProperties
import com.eyedetect.ai.R
import com.eyedetect.ai.data.AiReport
import com.eyedetect.ai.data.ApiClient
import com.eyedetect.ai.ui.theme.Spacing
import kotlinx.coroutines.launch

const val PRIVACY_URL = "https://eye-detect-landing.vercel.app/privacy.html"

private const val PREFS = "compliance_prefs"
private const val KEY_CONSENT = "data_consent_v1"

fun openUrl(context: Context, url: String) {
    try {
        context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url)))
    } catch (_: ActivityNotFoundException) {
        // Brauzer yo'q — jim o'tamiz.
    }
}

/**
 * Birinchi ishga tushishda ma'lumot yig'ilishi haqida ochiq ogohlantirish (Play "prominent disclosure").
 * Rozi bo'lmaguncha ilova ishlatilmaydi; "Rad etish" ilovani yopadi.
 */
@Composable
fun DataConsentGate(content: @Composable () -> Unit) {
    val context = LocalContext.current
    val prefs = remember { context.getSharedPreferences(PREFS, Context.MODE_PRIVATE) }
    var accepted by remember { mutableStateOf(prefs.getBoolean(KEY_CONSENT, false)) }
    content()
    if (!accepted) {
        AlertDialog(
            onDismissRequest = {},
            properties = DialogProperties(dismissOnBackPress = false, dismissOnClickOutside = false),
            title = { Text(stringResource(R.string.consent_title)) },
            text = {
                Column(Modifier.verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(Spacing.sm)) {
                    Text(stringResource(R.string.consent_body), style = MaterialTheme.typography.bodyMedium)
                    TextButton(onClick = { openUrl(context, PRIVACY_URL) }) { Text(stringResource(R.string.about_privacy)) }
                }
            },
            confirmButton = {
                TextButton(onClick = {
                    prefs.edit().putBoolean(KEY_CONSENT, true).apply()
                    accepted = true
                }) { Text(stringResource(R.string.consent_agree)) }
            },
            dismissButton = {
                TextButton(onClick = { (context as? Activity)?.finish() }) { Text(stringResource(R.string.consent_decline)) }
            },
        )
    }
}

private val REASONS = listOf(
    "incorrect" to R.string.report_reason_incorrect,
    "offensive" to R.string.report_reason_offensive,
    "other" to R.string.report_reason_other,
)

/** AI natijasini noto'g'ri yoki nomaqbul deb belgilash — ilovadan chiqmasdan serverga yuboriladi. */
@Composable
fun ReportAiButton(targetId: String, kind: String) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    var open by rememberSaveable { mutableStateOf(false) }
    var reason by rememberSaveable { mutableStateOf("incorrect") }
    var note by rememberSaveable { mutableStateOf("") }
    var sending by remember { mutableStateOf(false) }

    TextActionButton(stringResource(R.string.report_ai_button), { open = true })
    if (!open) return
    AlertDialog(
        onDismissRequest = { if (!sending) open = false },
        title = { Text(stringResource(R.string.report_ai_title)) },
        text = {
            Column {
                REASONS.forEach { (code, label) ->
                    Row(
                        Modifier.fillMaxWidth().selectable(reason == code, role = Role.RadioButton) { reason = code },
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        RadioButton(selected = reason == code, onClick = null)
                        Text(stringResource(label), Modifier.padding(start = Spacing.sm))
                    }
                }
                OutlinedTextField(
                    value = note,
                    onValueChange = { note = it.take(500) },
                    label = { Text(stringResource(R.string.report_note_hint)) },
                    modifier = Modifier.fillMaxWidth(),
                )
            }
        },
        confirmButton = {
            TextButton(enabled = !sending, onClick = {
                sending = true
                scope.launch {
                    val ok = runCatching { ApiClient.reportAi(AiReport(targetId, kind, reason, note.trim())) }.isSuccess
                    sending = false
                    if (ok) { open = false; note = "" }
                    Toast.makeText(context, if (ok) R.string.report_sent else R.string.report_failed, Toast.LENGTH_SHORT).show()
                }
            }) { Text(stringResource(R.string.report_send)) }
        },
        dismissButton = {
            TextButton(enabled = !sending, onClick = { open = false }) { Text(stringResource(R.string.common_cancel)) }
        },
    )
}
