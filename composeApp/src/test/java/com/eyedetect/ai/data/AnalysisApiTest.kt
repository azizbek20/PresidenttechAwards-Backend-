package com.eyedetect.ai.data

import io.ktor.client.HttpClient
import io.ktor.client.engine.mock.MockEngine
import io.ktor.client.engine.mock.respond
import io.ktor.http.HttpHeaders
import io.ktor.http.HttpStatusCode
import io.ktor.http.headersOf
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Test

/** [KtorAnalysisApi.readyTypes]: faqat `model_ready=true` turlar qaytadi. */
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
}
