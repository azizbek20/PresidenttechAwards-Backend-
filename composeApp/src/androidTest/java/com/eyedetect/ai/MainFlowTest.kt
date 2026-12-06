package com.eyedetect.ai

import android.Manifest
import androidx.activity.ComponentActivity
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.hasSetTextAction
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performTextInput
import androidx.test.rule.GrantPermissionRule
import com.eyedetect.ai.ui.theme.EyeDetectTheme
import org.junit.Rule
import org.junit.Test

/**
 * Asosiy skrining oqimining navigatsiya qismini sinaydi: Bosh ekran -> "Skrining" ->
 * Bemor ID kiritish -> "Davom etish" -> Kamera ekrani. Haqiqiy kamera surati olish
 * qurilma/emulyator kamerasiga bog'liq bo'lgani uchun bu yerda sinalmaydi; kamera
 * ruxsati test tomonidan beriladi, shunda tizim dialogi Compose tekshiruvini to'xtatmaydi.
 * Natija ko'rsatilishi alohida — [com.eyedetect.ai.ui.ResultScreenTest] da,
 * to'g'ridan-to'g'ri `ResultScreen`ni fake holat bilan tekshiradi.
 */
class MainFlowTest {

    @get:Rule
    val permissionRule = GrantPermissionRule.grant(Manifest.permission.CAMERA)

    @get:Rule
    val composeRule = createAndroidComposeRule<ComponentActivity>()

    @Test
    fun patientEntryLeadsToCameraScreen() {
        composeRule.setContent {
            EyeDetectTheme { AppRoot() }
        }

        composeRule.onNodeWithText(composeRule.activity.getString(R.string.home_screening_title)).performClick()

        composeRule.onNode(hasSetTextAction())
            .performTextInput("P-0001")

        composeRule.onNodeWithText(composeRule.activity.getString(R.string.patient_continue)).performClick()

        composeRule.onNodeWithContentDescription(
            composeRule.activity.getString(R.string.camera_shutter_content_desc)
        ).assertExists()
    }
}
