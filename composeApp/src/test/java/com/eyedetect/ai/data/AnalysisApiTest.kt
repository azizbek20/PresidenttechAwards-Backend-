package com.eyedetect.ai.data

import io.ktor.client.HttpClient
import io.ktor.client.engine.mock.MockEngine
import io.ktor.client.engine.mock.respond
import io.ktor.client.engine.mock.toByteArray
import io.ktor.http.HttpHeaders
import io.ktor.http.HttpStatusCode
import io.ktor.http.headersOf
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/** [KtorAnalysisApi]: tayyor turlar va `/analyze` multipart qismlari. */
class AnalysisApiTest {

    @Test
    fun readyTypesKeepsOnlyModelReadyCodes() = runBlocking {
        var path = ""
        val engine = MockEngine { request ->
            path = request.url.encodedPath
            respond(
                """
                [
                  {"code": "external_eye", "label": "Ko'z", "description": "", "asks_body_site": false,
                   "model_ready": true, "conditions": []},
                  {"code": "skin", "label": "Teri", "description": "", "asks_body_site": true,
                   "model_ready": false, "conditions": []}
                ]
                """.trimIndent(),
                HttpStatusCode.OK,
                headersOf(HttpHeaders.ContentType, "application/json"),
            )
        }
        val api = KtorAnalysisApi(HttpClient(engine) { configureApi(apiKey = "test-key") }) {
            "http://backend.test/"
        }

        assertEquals(setOf("external_eye"), api.readyTypes())
        assertEquals("/api/v1/analysis/types", path)
    }

    private suspend fun sentParts(bothEyes: ByteArray?): String {
        var body = ""
        val engine = MockEngine { request ->
            body = String(request.body.toByteArray(), Charsets.ISO_8859_1)
            respond(
                """{"analysis_id": "a1", "analysis_type": "external_eye", "analysis_label": "Ko'z", "risk_level": "low"}""",
                HttpStatusCode.OK,
                headersOf(HttpHeaders.ContentType, "application/json"),
            )
        }
        val api = KtorAnalysisApi(HttpClient(engine) { configureApi(apiKey = "test-key") }) {
            "http://backend.test/"
        }
        api.analyze(
            fileBytes = byteArrayOf(1, 2, 3),
            fileName = "close.jpg",
            analysisType = AnalysisTypes.EXTERNAL_EYE,
            patientId = null,
            bodySite = null,
            onProgress = null,
            bothEyesBytes = bothEyes,
        )
        return body
    }

    @Test
    fun analyzeSendsTheBothEyesPhotoAsItsOwnPart() = runBlocking {
        val body = sentParts(bothEyes = byteArrayOf(4, 5, 6))
        assertTrue(body.contains("close.jpg")) // the close-up is still the `file` part
        assertTrue(body.contains("file_both_eyes"))
    }

    @Test
    fun analyzeWithoutTheBothEyesPhotoSendsNoSuchPart() = runBlocking {
        val body = sentParts(bothEyes = null)
        assertFalse(body.contains("file_both_eyes"))
    }
}
