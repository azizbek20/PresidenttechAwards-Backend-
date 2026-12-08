package com.eyedetect.ai.ui.components

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.CheckCircle
import androidx.compose.material.icons.filled.WarningAmber
import androidx.compose.material3.Icon
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import android.graphics.Bitmap
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.lerp
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import coil.compose.AsyncImage
import com.eyedetect.ai.R
import com.eyedetect.ai.EyeSymmetryUiState
import com.eyedetect.ai.data.ApiClient
import com.eyedetect.ai.data.PredictResponse
import com.eyedetect.ai.ui.eyeShortLabel
import com.eyedetect.ai.vision.PupilHeuristicResult
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import com.eyedetect.ai.ui.theme.Sizing
import com.eyedetect.ai.ui.theme.Spacing
import com.eyedetect.ai.ui.theme.TrafficGreen
import com.eyedetect.ai.ui.theme.TrafficGreenContainer
import com.eyedetect.ai.ui.theme.TrafficGrey
import com.eyedetect.ai.ui.theme.TrafficRed
import com.eyedetect.ai.ui.theme.TrafficYellow
import com.eyedetect.ai.ui.theme.OnTrafficGreenContainer
import com.eyedetect.ai.ui.theme.OnTrafficGreenContainerDark
import com.eyedetect.ai.ui.theme.OnTrafficYellowContainer
import com.eyedetect.ai.ui.theme.OnTrafficYellowContainerDark
import com.eyedetect.ai.ui.theme.TrafficGreenContainerDark
import com.eyedetect.ai.ui.theme.TrafficYellowContainerDark
import com.eyedetect.ai.ui.theme.decisionColor
import com.eyedetect.ai.ui.theme.decisionIcon
import com.eyedetect.ai.ui.theme.isUngradableDecision

// =====================================================================
//  TUGMALAR — dala uchun kattalashtirilgan (6-hujjat, 4.2)
// =====================================================================

/** Asosiy (Filled) tugma — 56 dp, ekrandagi bosh harakat. */
@Composable
fun PrimaryButton(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    enabled: Boolean = true,
    containerColor: Color = MaterialTheme.colorScheme.primary,
) {
    Button(
        onClick = onClick,
        enabled = enabled,
        modifier = modifier.fillMaxWidth().height(Sizing.buttonHeight),
        shape = RoundedCornerShape(28.dp),
        colors = ButtonDefaults.buttonColors(containerColor = containerColor),
    ) { Text(text, style = MaterialTheme.typography.labelLarge) }
}

/** Ikkilamchi (Outlined) tugma — 56 dp, muqobil harakat. */
@Composable
fun SecondaryButton(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    enabled: Boolean = true,
) {
    OutlinedButton(
        onClick = onClick,
        enabled = enabled,
        modifier = modifier.fillMaxWidth().height(Sizing.buttonHeight),
        shape = RoundedCornerShape(28.dp),
    ) { Text(text, style = MaterialTheme.typography.labelLarge) }
}

/** Matn tugmasi — kam ahamiyatli harakat ("Bekor qilish", "← Orqaga"). */
@Composable
fun TextActionButton(text: String, onClick: () -> Unit, modifier: Modifier = Modifier) {
    TextButton(onClick = onClick, modifier = modifier.height(Sizing.touchMin)) {
        Text(text, style = MaterialTheme.typography.labelLarge)
    }
}

// =====================================================================
//  STATUS / HOLAT
// =====================================================================

/** Ijobiy/axborot banneri — yashil (galereya tanlovi kabi neytral eslatmalar uchun).
 * Qorong'i rejimda och pastel fon (yorug' rejim tovushi) sirt bilan mos kelmasligi
 * uchun to'q, kam to'yingan variant ishlatiladi. */
@Composable
fun InfoBanner(text: String, modifier: Modifier = Modifier) {
    val dark = isSystemInDarkTheme()
    val bg = if (dark) TrafficGreenContainerDark else TrafficGreenContainer
    val onBg = if (dark) OnTrafficGreenContainerDark else OnTrafficGreenContainer
    Row(
        modifier = modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(10.dp))
            .background(bg)
            .padding(Spacing.md),
        horizontalArrangement = Arrangement.spacedBy(Spacing.sm),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Icon(Icons.Filled.CheckCircle, contentDescription = null, tint = onBg, modifier = Modifier.size(20.dp))
        Text(text, style = MaterialTheme.typography.bodyMedium, color = onBg)
    }
}

/** Yuqoridagi server ulanish indikatori (6-hujjat, 6.A). */
@Composable
fun StatusBadge(online: Boolean, modifier: Modifier = Modifier) {
    val color = if (online) TrafficGreen else TrafficRed
    val label = if (online) stringResource(R.string.status_online) else stringResource(R.string.status_offline)
    val contentDesc = stringResource(R.string.status_content_desc, label)
    Row(
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(Spacing.sm),
        modifier = modifier
            .clip(RoundedCornerShape(50))
            .background(color.copy(alpha = 0.12f))
            .padding(horizontal = Spacing.md, vertical = 6.dp)
            .semantics { contentDescription = contentDesc },
    ) {
        Box(Modifier.size(9.dp).clip(CircleShape).background(color))
        Text(label, color = color, style = MaterialTheme.typography.bodyMedium,
            fontWeight = FontWeight.SemiBold)
    }
}

// =====================================================================
//  BEMOR KIRISH
// =====================================================================

/** Katta bemor ID maydoni (6-hujjat, 6.A). */
@Composable
fun PatientIdField(value: String, onChange: (String) -> Unit, modifier: Modifier = Modifier) {
    OutlinedTextField(
        value = value,
        onValueChange = onChange,
        label = { Text(stringResource(R.string.patient_id_label)) },
        placeholder = { Text(stringResource(R.string.patient_id_placeholder)) },
        singleLine = true,
        shape = RoundedCornerShape(Sizing.fieldRadius),
        modifier = modifier.fillMaxWidth(),
    )
}

/** "O'ng/Chap ko'z" segment tanlagichi — butun karta bosiladi (6-hujjat, 6.A). */
@Composable
fun EyeSelector(selected: String, onSelect: (String) -> Unit, modifier: Modifier = Modifier) {
    Row(modifier = modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(Spacing.md)) {
        listOf("right" to stringResource(R.string.common_eye_right), "left" to stringResource(R.string.common_eye_left)).forEach { (value, label) ->
            val isSel = selected == value
            val contentDesc = if (isSel) stringResource(R.string.common_content_desc_selected, label) else label
            Card(
                modifier = Modifier
                    .weight(1f)
                    .height(Sizing.buttonHeight)
                    .selectable(selected = isSel, onClick = { onSelect(value) })
                    .semantics { contentDescription = contentDesc },
                shape = RoundedCornerShape(Sizing.fieldRadius),
                colors = CardDefaults.cardColors(
                    containerColor = if (isSel) MaterialTheme.colorScheme.primaryContainer
                    else MaterialTheme.colorScheme.surface,
                ),
                border = BorderStroke(
                    1.5.dp,
                    if (isSel) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.outlineVariant,
                ),
            ) {
                Box(Modifier.fillMaxWidth().height(Sizing.buttonHeight), contentAlignment = Alignment.Center) {
                    Text(
                        label,
                        style = MaterialTheme.typography.labelLarge,
                        fontWeight = FontWeight.SemiBold,
                        color = if (isSel) MaterialTheme.colorScheme.onPrimaryContainer
                        else MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
        }
    }
}

// =====================================================================
//  NATIJA KOMPONENTLARI (6-hujjat, 6.D)
// =====================================================================

/**
 * Referable DR ehtimolini foizda ko'rsatadi. 0 dan katta, lekin 1 % dan kichik qiymat
 * "0%" emas, "<1%" bo'ladi — aks holda shifokor uni "model hech narsa bilmaydi" deb
 * o'qishi mumkin.
 */
fun formatProbabilityPercent(probability: Double): String =
    if (isBelowOnePercent(probability)) "<1%" else "${(probability * 100).toInt()}%"

private fun isBelowOnePercent(probability: Double): Boolean = probability > 0.0 && probability < 0.01

/** [formatProbabilityPercent]ning ekran o'quvchi (TalkBack) uchun so'z bilan aytiladigan shakli. */
@Composable
private fun spokenProbability(probability: Double): String =
    if (isBelowOnePercent(probability)) {
        stringResource(R.string.result_probability_below_one_spoken)
    } else {
        stringResource(R.string.result_probability_percent_spoken, (probability * 100).toInt())
    }

/** Svetofor qaror kartasi — eng tepa, eng katta element. */
@Composable
fun TrafficLightCard(result: PredictResponse, modifier: Modifier = Modifier) {
    val bg = decisionColor(result.decision)
    val icon = decisionIcon(result.decision)
    val ungradable = isUngradableDecision(result.decision)
    val resultContentDesc = if (ungradable) {
        stringResource(R.string.result_content_desc_ungradable, result.decisionText)
    } else {
        stringResource(R.string.result_content_desc_graded, result.decisionText, spokenProbability(result.probability))
    }

    // Kapsula: svetofor rangi saqlanadi; gradient faqat to'qroq tomonga — oq matn kontrasti pasaymaydi.
    val gradient = Brush.horizontalGradient(listOf(lerp(bg, Color.Black, 0.18f), bg))

    Row(
        modifier = modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(32.dp))
            .background(gradient)
            .padding(horizontal = Spacing.xl, vertical = Spacing.xl)
            .semantics { contentDescription = resultContentDesc },
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(Spacing.lg),
    ) {
        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(Spacing.xs)) {
            Text(
                eyeShortLabel(result.eye).uppercase(),
                color = Color.White.copy(alpha = 0.85f),
                style = MaterialTheme.typography.labelMedium,
                letterSpacing = 1.2.sp,
            )
            Text(
                result.decisionText,
                color = Color.White,
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.SemiBold,
            )
            if (ungradable) {
                Text(
                    stringResource(R.string.result_ungradable),
                    color = Color.White.copy(alpha = 0.92f),
                    style = MaterialTheme.typography.titleMedium,
                )
            } else {
                Text(
                    formatProbabilityPercent(result.probability),
                    color = Color.White,
                    fontSize = 40.sp,
                    fontWeight = FontWeight.ExtraBold,
                )
                Text(
                    stringResource(R.string.result_confidence),
                    color = Color.White.copy(alpha = 0.9f),
                    style = MaterialTheme.typography.bodyMedium,
                )
            }
        }
        Box(
            Modifier.size(72.dp).clip(CircleShape).background(Color.White.copy(alpha = 0.2f)),
            contentAlignment = Alignment.Center,
        ) {
            Icon(icon, contentDescription = null, tint = Color.White, modifier = Modifier.size(40.dp))
        }
    }
}

/** Yuborilgan ko'z surati — natija kapsulasi ostida, pastki chapda "asl rasm · ko'z" yorlig'i.
 * [photo] `null` bo'lsa (masalan, ilova qayta ochilgan) hech narsa chizmaydi. */
@Composable
fun EyePhotoCard(photo: Bitmap?, eye: String?) {
    if (photo == null) return
    val image = remember(photo) { photo.asImageBitmap() }
    Box(
        Modifier
            .fillMaxWidth()
            .aspectRatio(4f / 3f)
            .clip(RoundedCornerShape(24.dp)),
    ) {
        Image(
            bitmap = image,
            contentDescription = stringResource(R.string.result_original_image_content_desc),
            contentScale = ContentScale.Crop,
            modifier = Modifier.matchParentSize(),
        )
        Text(
            "${stringResource(R.string.result_original_image)} · ${eyeShortLabel(eye)}",
            color = Color.White,
            style = MaterialTheme.typography.labelLarge,
            modifier = Modifier
                .align(Alignment.BottomStart)
                .padding(Spacing.md)
                .clip(CircleShape)
                .background(Color.Black.copy(alpha = 0.45f))
                .padding(horizontal = Spacing.md, vertical = Spacing.xs),
        )
    }
}

/** Umumiy karta karkasi (sarlavha + tarkib). */
@Composable
private fun SectionCard(title: String, content: @Composable () -> Unit) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(24.dp),
        // Chegarasiz oq karta kulrang ekran fonida (ResultScreen) — yengil soya bilan ajraladi.
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
        elevation = CardDefaults.cardElevation(defaultElevation = 1.dp),
    ) {
        Column(Modifier.padding(Spacing.xl), verticalArrangement = Arrangement.spacedBy(Spacing.sm)) {
            Text(
                title,
                style = MaterialTheme.typography.titleMedium,
                fontWeight = FontWeight.SemiBold,
                color = MaterialTheme.colorScheme.onSurface,
            )
            content()
        }
    }
}

@Composable
private fun KeyValueRow(key: String, value: String, valueColor: Color = MaterialTheme.colorScheme.onSurface) {
    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
        Text(key, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
        Text(value, style = MaterialTheme.typography.bodyMedium, fontWeight = FontWeight.SemiBold, color = valueColor)
    }
}

/** Klinik tafsilot kartasi. */
@Composable
fun ClinicalDetailCard(result: PredictResponse) {
    SectionCard(stringResource(R.string.result_clinical_details)) {
        val ungradable = isUngradableDecision(result.decision)
        if (!ungradable) {
            KeyValueRow(stringResource(R.string.result_icdr_grade), "${result.icdrGrade} — ${result.gradeLabel}")
        }
        KeyValueRow(
            stringResource(R.string.result_image_quality),
            result.quality,
            valueColor = if (ungradable) TrafficGrey else MaterialTheme.colorScheme.onSurface,
        )
        val pid = result.patientId ?: stringResource(R.string.result_unknown_patient)
        val eye = eyeShortLabel(result.eye)
        KeyValueRow(stringResource(R.string.result_patient_eye), "$pid · $eye")
        KeyValueRow(stringResource(R.string.result_model), modelDisplayName(result.modelVersion))
    }
}

/**
 * Ekranda ko'rsatiladigan model nomi. Bulutli vision API (server `model_version`i
 * "claude-…/prompt-…") foydalanuvchiga "Bulutli vision AI (API)" deb ko'rsatiladi;
 * boshqa versiyalar (mock, oflayn TFLite) o'zgarishsiz. Server va tarix bazasida
 * to'liq `model_version` saqlanib qoladi.
 */
@Composable
fun modelDisplayName(modelVersion: String): String =
    if (modelVersion.startsWith("claude")) stringResource(R.string.result_model_cloud_api) else modelVersion

/**
 * Mahalliy CV evristikasi kartasi (xiralik/opacity + qizil refleks) — backend
 * natijasidan MUSTAQIL, tashxis emas, faqat qo'shimcha skrining ko'rsatkichi.
 * `result` `null` bo'lsa (hali hisoblanmagan yoki muvaffaqiyatsiz) hech narsa chizmaydi.
 */
@Composable
fun PupilHeuristicCard(result: PupilHeuristicResult?) {
    if (result == null) return
    SectionCard(stringResource(R.string.result_local_heuristic_title)) {
        Text(
            stringResource(R.string.result_local_heuristic_disclaimer),
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        Spacer(Modifier.height(2.dp))
        QualityRow(stringResource(R.string.result_local_opacity), result.opacity)
        QualityRow(stringResource(R.string.result_local_red_reflex), result.redReflex)
        if (!result.regionFound) {
            Text(
                stringResource(R.string.result_local_no_region),
                style = MaterialTheme.typography.bodySmall,
                color = TrafficGrey,
            )
        }
    }
}

/**
 * Ikki ko'z simmetriyasi kartasi — joriy ko'zning mahalliy evristika natijasini bemorning
 * qarshi ko'zi uchun oldin saqlangan natija bilan solishtiradi (klinikadagi Bruckner testi
 * g'oyasiga o'xshash: ikkala ko'z orasidagi sezilarli farq, har biri alohida "normal" ko'rinsa
 * ham, ogohlantiruvchi belgi hisoblanadi). `state` `null` bo'lsa (bemor ID yo'q yoki qarshi
 * ko'z hali skrining qilinmagan) hech narsa chizmaydi. Tashxis emas.
 */
@Composable
fun EyeSymmetryCard(state: EyeSymmetryUiState?) {
    if (state == null) return
    val comparedEyeLabel = eyeShortLabel(state.comparedEye)
    val dateLabel = remember(state.comparedAtMs) {
        SimpleDateFormat("dd MMM, HH:mm", Locale.getDefault()).format(Date(state.comparedAtMs))
    }

    SectionCard(stringResource(R.string.result_symmetry_title)) {
        Text(
            stringResource(R.string.result_symmetry_disclaimer),
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        Spacer(Modifier.height(2.dp))
        QualityRow(stringResource(R.string.result_symmetry_row), state.comparison.level)
        Text(
            stringResource(R.string.result_symmetry_compared_with, comparedEyeLabel, dateLabel),
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
    }
}

/**
 * Heatmap kartasi — asl rasm + Grad-CAM yonma-yon (6-hujjat, 6.D.3).
 * Server heatmap bermasa (Claude engine'da Grad-CAM yo'q) karta umuman ko'rsatilmaydi:
 * aks holda "issiq (qizil) joylar" yozuvi heatmap'siz yolg'iz asl rasm ostida qolardi.
 */
@Composable
fun HeatmapCard(result: PredictResponse) {
    val origUrl = ApiClient.absoluteUrl(result.imageUrl)
    val heatUrl = ApiClient.absoluteUrl(result.heatmapUrl) ?: return

    SectionCard(stringResource(R.string.result_heatmap_title)) {
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(Spacing.sm)) {
            origUrl?.let { url ->
                HeatCell(
                    caption = stringResource(R.string.result_original_image),
                    url = url,
                    desc = stringResource(R.string.result_original_image_content_desc),
                    modifier = Modifier.weight(1f),
                )
            }
            HeatCell(
                caption = stringResource(R.string.result_gradcam),
                url = heatUrl,
                desc = stringResource(R.string.result_gradcam_content_desc),
                modifier = Modifier.weight(1f),
            )
        }
        Text(
            stringResource(R.string.result_heatmap_note),
            style = MaterialTheme.typography.bodyMedium,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
    }
}

@Composable
private fun HeatCell(caption: String, url: String, desc: String, modifier: Modifier = Modifier) {
    Column(modifier, horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(Spacing.xs)) {
        Text(caption, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
        AsyncImage(
            model = url,
            contentDescription = desc,
            modifier = Modifier.fillMaxWidth().clip(RoundedCornerShape(10.dp)),
        )
    }
}

/** Keyingi qadam tavsiyasi (6-hujjat, 6.D.4). */
@Composable
fun RecommendationCard(decision: String) {
    val text = when (decision) {
        "REFER" -> stringResource(R.string.result_recommendation_refer)
        "NO_REFER" -> stringResource(R.string.result_recommendation_no_refer)
        else -> stringResource(R.string.result_recommendation_ungradable)
    }
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(24.dp))
            .background(MaterialTheme.colorScheme.primaryContainer.copy(alpha = 0.35f))
            .padding(Spacing.lg),
        horizontalArrangement = Arrangement.spacedBy(Spacing.sm),
    ) {
        Text("➜", color = MaterialTheme.colorScheme.primary, fontWeight = FontWeight.Bold)
        Text(text, style = MaterialTheme.typography.bodyLarge)
    }
}

/** Majburiy disklaymer (har natijada). */
@Composable
fun DisclaimerText(text: String) {
    Text(
        text,
        style = MaterialTheme.typography.bodyMedium,
        color = MaterialTheme.colorScheme.onSurfaceVariant,
    )
}

/** Ogohlantiruvchi banner (masalan UNGRADABLE "kasallik yo'q emas"). Qorong'i rejimda
 * [InfoBanner]dagi kabi to'q, kam to'yingan fon variantiga o'tadi. */
@Composable
fun WarningBanner(text: String) {
    val dark = isSystemInDarkTheme()
    val bg = if (dark) TrafficYellowContainerDark else com.eyedetect.ai.ui.theme.TrafficYellowContainer
    val onBg = if (dark) OnTrafficYellowContainerDark else OnTrafficYellowContainer
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(24.dp))
            .background(bg)
            .padding(Spacing.lg),
        horizontalArrangement = Arrangement.spacedBy(Spacing.sm),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Icon(Icons.Filled.WarningAmber, contentDescription = null, tint = onBg, modifier = Modifier.size(20.dp))
        Text(text, style = MaterialTheme.typography.bodyMedium, color = onBg)
    }
}

// =====================================================================
//  HOLAT EKRANLARI
// =====================================================================

/** Yuklanish + progress qadamlari (6-hujjat, 6.C). [progress] (0f..1f) haqiqiy multipart
 * yuklash ulushi bo'lsa (hali 1f'ga yetmagan), 0-qadam aniq foizni ko'rsatadi; bayt darajasida
 * bundan keyingi bosqichlar (sifat/tahlil/tayyorlash) backend tomonidan alohida signal
 * yuborilmagani uchun bilinmaydi, shu sababli yuklash tugagach umumiy spinner ko'rsatiladi. */
@Composable
fun LoadingState(progress: Float? = null, onCancel: (() -> Unit)? = null) {
    val steps = listOf(
        stringResource(R.string.loading_step_uploaded),
        stringResource(R.string.loading_step_quality),
        stringResource(R.string.loading_step_analyzing),
        stringResource(R.string.loading_step_preparing),
    )
    val uploading = progress != null && progress < 1f
    val activeStep = if (uploading) 0 else 2
    Column(
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(Spacing.lg),
        modifier = Modifier.fillMaxWidth().padding(Spacing.xl),
    ) {
        if (uploading) {
            LinearProgressIndicator(progress = { progress!! }, modifier = Modifier.fillMaxWidth())
            Text(
                stringResource(R.string.loading_uploading_percent, (progress!! * 100).toInt()),
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        } else {
            CircularProgressIndicator()
        }
        Text(stringResource(R.string.loading_title), style = MaterialTheme.typography.titleMedium)
        Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(Spacing.sm)) {
            steps.forEachIndexed { i, label ->
                val done = i < activeStep
                val active = i == activeStep
                val dotColor = when {
                    done -> TrafficGreen
                    active -> MaterialTheme.colorScheme.primary
                    else -> MaterialTheme.colorScheme.outlineVariant
                }
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(Spacing.md)) {
                    Box(Modifier.size(16.dp).clip(CircleShape).background(dotColor), contentAlignment = Alignment.Center) {
                        if (done) Text("✓", color = Color.White, fontSize = 9.sp)
                    }
                    Text(
                        label,
                        style = MaterialTheme.typography.bodyMedium,
                        fontWeight = if (active) FontWeight.SemiBold else FontWeight.Normal,
                        color = if (done || active) MaterialTheme.colorScheme.onSurface else MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
        }
        if (onCancel != null) {
            Spacer(Modifier.height(Spacing.xs))
            TextActionButton(stringResource(R.string.common_cancel), onCancel)
        }
    }
}

/** Xato holati — harakatga yo'naltiruvchi (6-hujjat, 6.F). */
@Composable
fun ErrorState(message: String, onRetry: () -> Unit, onNewPatient: () -> Unit) {
    Column(
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(Spacing.lg),
        modifier = Modifier.fillMaxWidth().padding(Spacing.xl),
    ) {
        Icon(
            Icons.Filled.WarningAmber,
            contentDescription = null,
            tint = MaterialTheme.colorScheme.error,
            modifier = Modifier.size(48.dp),
        )
        Text(stringResource(R.string.error_title), style = MaterialTheme.typography.headlineSmall)
        Text(
            message,
            style = MaterialTheme.typography.bodyLarge,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            textAlign = TextAlign.Center,
        )
        Spacer(Modifier.height(Spacing.xs))
        PrimaryButton(stringResource(R.string.common_retry), onRetry)
        SecondaryButton(stringResource(R.string.common_new_patient), onNewPatient)
    }
}

/** Internet yo'qligi sababli rasm navbatga qo'yilgan holat — WorkManager ulanish tiklangach
 * o'zi yuboradi, foydalanuvchi hech narsa qilishi shart emas (PLAN.md 4-band, offline navbat). */
@Composable
fun QueuedState(onDone: () -> Unit) {
    Column(
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(Spacing.lg),
        modifier = Modifier.fillMaxWidth().padding(Spacing.xl),
    ) {
        Text("📶", fontSize = 48.sp)
        Text(stringResource(R.string.queued_title), style = MaterialTheme.typography.headlineSmall)
        Text(
            stringResource(R.string.queued_message),
            style = MaterialTheme.typography.bodyLarge,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            textAlign = TextAlign.Center,
        )
        Spacer(Modifier.height(Spacing.xs))
        PrimaryButton(stringResource(R.string.queued_ok_button), onDone)
    }
}

// =====================================================================
//  KAMERA KOMPONENTLARI (6-hujjat, 6.B)
// =====================================================================

enum class QualityLevel { GOOD, WARN, BAD }

private fun qualityColor(level: QualityLevel): Color = when (level) {
    QualityLevel.GOOD -> TrafficGreen
    QualityLevel.WARN -> TrafficYellow
    QualityLevel.BAD -> TrafficRed
}

/** Real-vaqt kamera sifat paneli — uch svetofor nuqta + matn (6-hujjat, 6.B.3). */
@Composable
fun QualityPanel(
    focus: QualityLevel,
    light: QualityLevel,
    position: QualityLevel,
    modifier: Modifier = Modifier,
) {
    Column(
        modifier = modifier
            .clip(RoundedCornerShape(12.dp))
            .background(Color.Black.copy(alpha = 0.6f))
            .padding(horizontal = Spacing.md, vertical = Spacing.sm),
        verticalArrangement = Arrangement.spacedBy(6.dp),
    ) {
        QualityRow(stringResource(R.string.quality_focus), focus, textColor = Color.White)
        QualityRow(stringResource(R.string.quality_light), light, textColor = Color.White)
        QualityRow(stringResource(R.string.quality_position), position, textColor = Color.White)
    }
}

@Composable
private fun QualityRow(
    label: String,
    level: QualityLevel,
    // Kamera paneli qora fonda turadi (oq matn); natija kartalari esa oq fonda —
    // u yerda mavzuning oddiy matn rangi kerak, aks holda yozuv ko'rinmay qoladi.
    textColor: Color = MaterialTheme.colorScheme.onSurface,
) {
    val text = when (level) {
        QualityLevel.GOOD -> stringResource(R.string.quality_good)
        QualityLevel.WARN -> stringResource(R.string.quality_warn)
        QualityLevel.BAD -> stringResource(R.string.quality_bad)
    }
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(Spacing.sm)) {
        Box(Modifier.size(10.dp).clip(CircleShape).background(qualityColor(level)))
        Text(stringResource(R.string.quality_row_format, label, text), color = textColor, style = MaterialTheme.typography.bodyMedium)
    }
}

/** 72 dp doiraviy kamera zatvor tugmasi (6-hujjat, 4.2). Ichida ikonka yo'q — foydalanuvchi
 * allaqachon kamera ko'rish oynasida turibdi, standart iOS/Android zatvor uslubiga mos
 * oddiy doira yetarli (avvalgi 📷 emojisi ortiqcha va OEM shriftiga qarab bir xilda
 * ko'rinmasdi). */
@Composable
fun ShutterButton(enabled: Boolean, onClick: () -> Unit, modifier: Modifier = Modifier) {
    val ring = if (enabled) TrafficGreen else MaterialTheme.colorScheme.outlineVariant
    val contentDesc = stringResource(R.string.camera_shutter_content_desc)
    Box(
        modifier = modifier
            .size(Sizing.shutter)
            .clip(CircleShape)
            .background(ring)
            .padding(5.dp)
            .semantics { contentDescription = contentDesc },
        contentAlignment = Alignment.Center,
    ) {
        Box(
            Modifier
                .fillMaxWidth()
                .height(Sizing.shutter)
                .clip(CircleShape)
                .background(Color.White)
                .selectable(selected = false, enabled = enabled, onClick = onClick),
        )
    }
}
