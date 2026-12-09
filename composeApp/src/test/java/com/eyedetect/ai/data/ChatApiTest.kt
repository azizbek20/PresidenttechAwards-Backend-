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

class ChatApiTest {
    @Test
    fun `chat posts message and parses reply`() = runBlocking {
        var requestPath = ""
        var apiKey: String? = null
        val client = HttpClient(MockEngine { request ->
            requestPath = request.url.encodedPath
            apiKey = request.headers["X-API-Key"]
            respond(
                """{"reply":"General eye-care advice"}""",
                HttpStatusCode.OK,
                headersOf(HttpHeaders.ContentType, "application/json"),
            )
        }) { configureApi(apiKey = "test-key") }
        val api = KtorChatApi(client) { "http://backend.test/" }

        val reply = api.send("My eyes feel dry")

        assertEquals("http://backend.test/api/v1/chat", "http://backend.test/" + requestPath.removePrefix("/"))
        assertEquals("test-key", apiKey)
        assertEquals("General eye-care advice", reply.reply)
    }
}
