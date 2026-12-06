package com.eyedetect.ai.ui.analysis

import androidx.activity.ComponentActivity
import androidx.compose.ui.test.assertIsEnabled
import androidx.compose.ui.test.assertIsNotEnabled
import androidx.compose.ui.test.assertIsOff
import androidx.compose.ui.test.assertIsOn
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import com.eyedetect.ai.AnalysisViewModel
import com.eyedetect.ai.R
import com.eyedetect.ai.data.AnalysisApi
import com.eyedetect.ai.data.AnalysisTypes
import com.eyedetect.ai.data.AnalyzeResponse
import com.eyedetect.ai.ui.theme.EyeDetectTheme
import org.junit.Rule
import org.junit.Test

class AnalysisConsentTest {

    @get:Rule
    val composeRule = createAndroidComposeRule<ComponentActivity>()

    @Test
    fun externalEyeUploadRequiresConsent() {
        val viewModel = AnalysisViewModel(composeRule.activity.application, NoOpAnalysisApi()).apply {
            selectType(AnalysisTypes.EXTERNAL_EYE)
        }

        composeRule.setContent {
            EyeDetectTheme {
                AnalysisCaptureScreen(viewModel, onAnalyze = {}, onBack = {})
            }
        }

        val cameraButton = composeRule.onNodeWithText(
            composeRule.activity.getString(R.string.analysis_take_photo)
        )
        val galleryButton = composeRule.onNodeWithText(
            composeRule.activity.getString(R.string.analysis_pick_gallery)
        )
        cameraButton.assertIsNotEnabled()
        galleryButton.assertIsNotEnabled()

        composeRule.onNodeWithTag("external_eye_consent")
            .assertIsOff()
            .performClick()
            .assertIsOn()

        cameraButton.assertIsEnabled()
        galleryButton.assertIsEnabled()
    }

    private class NoOpAnalysisApi : AnalysisApi {
        override suspend fun analyze(
            fileBytes: ByteArray,
            fileName: String,
            analysisType: String,
            patientId: String?,
            bodySite: String?,
            onProgress: ((Float) -> Unit)?,
        ): AnalyzeResponse = error("Not expected in this consent test")

        override suspend fun history(
            patientId: String?,
            limit: Int,
        ): List<AnalyzeResponse> = emptyList()
    }
}
