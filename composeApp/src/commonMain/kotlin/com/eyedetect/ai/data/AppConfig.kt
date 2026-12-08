package com.eyedetect.ai.data

expect object AppConfig {
    val API_BASE_URL: String
    val API_KEY: String
    val DEBUG: Boolean
    /** versionName, sent as X-App-Version. */
    val APP_VERSION: String
}
