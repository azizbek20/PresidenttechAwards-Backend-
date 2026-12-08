package com.eyedetect.ai.ui.components

import android.graphics.Bitmap
import android.provider.Settings
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.CheckCircle
import androidx.compose.material.icons.filled.Cloud
import androidx.compose.material.icons.filled.Place
import androidx.compose.material.icons.filled.Share
import androidx.compose.material.icons.filled.Visibility
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.State
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.clipPath
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.eyedetect.ai.R
import com.eyedetect.ai.data.PredictResponse
import com.eyedetect.ai.ui.eyeShortLabel
import com.eyedetect.ai.ui.theme.HeroBlue
import com.eyedetect.ai.ui.theme.HeroTeal
import com.eyedetect.ai.ui.theme.Ink
import com.eyedetect.ai.ui.theme.Mint
import com.eyedetect.ai.ui.theme.OnTrafficGreenContainer
import com.eyedetect.ai.ui.theme.TrafficGreenContainer
import com.eyedetect.ai.ui.theme.TrafficGrey
import com.eyedetect.ai.ui.theme.TrafficRed
import com.eyedetect.ai.ui.theme.TrafficRedContainer
import com.eyedetect.ai.ui.theme.decisionIcon
import com.eyedetect.ai.ui.theme.isUngradableDecision
import kotlin.math.cos
import kotlin.math.sin

// =====================================================================
//  NATIJA EKRANI: sarlavha, ko'z qatlamlari animatsiyasi, qaror kapsulasi,
//  surat + plitkalar, ICDR shkalasi, keyingi qadam.
// =====================================================================

/** "Ko'z tubi [ko'z belgisi] tahlili" sarlavhasi + bemor/ko'z qatori. */
@Composable
fun ResultHeadline(result: PredictResponse) {
    val titleSize = 34.sp
    Column {
        Text(
            stringResource(R.string.app_name),
            style = MaterialTheme.typography.titleMedium,
            fontWeight = FontWeight.Bold,
            color = MaterialTheme.colorScheme.primary,
        )
        Spacer(Modifier.height(12.dp))
        Text(stringResource(R.string.result_hero_title_1), fontSize = titleSize, fontWeight = FontWeight.Bold, lineHeight = 38.sp)
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            Box(
                Modifier
                    .width(70.dp)
                    .height(36.dp)
                    .clip(CircleShape)
                    .background(Brush.horizontalGradient(listOf(HeroTeal, HeroBlue)))
                    .padding(end = 4.dp),
                contentAlignment = Alignment.CenterEnd,
            ) {
                Box(Modifier.size(28.dp).clip(CircleShape).background(Color.White), contentAlignment = Alignment.Center) {
                    Icon(Icons.Filled.Visibility, contentDescription = null, tint = HeroBlue, modifier = Modifier.size(16.dp))
                }
            }
            Text(stringResource(R.string.result_hero_title_2), fontSize = titleSize, fontWeight = FontWeight.Bold, lineHeight = 38.sp)
        }
        Spacer(Modifier.height(8.dp))
        Text(
            stringResource(R.string.result_header, result.patientId ?: stringResource(R.string.result_unknown_patient)) +
                " · " + eyeShortLabel(result.eye),
            style = MaterialTheme.typography.bodyMedium,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
    }
}

// ---- Ko'z qatlamlari animatsiyasi -----------------------------------------

/** Bitta qatlam: z0 — yig'ilgan, z1 — ajralgan holatdagi chuqurlik; d — diametr (dizayn birligida). */
private class EyeLayer(val z0: Float, val z1: Float, val d: Float, val kind: Int)

// Orqadan oldinga chiziladi: ko'ruv nervi, to'r parda, tomirli parda, oqsil parda, gavhar, rangdor parda, shox parda.
private val EyeLayers = listOf(
    EyeLayer(-6f, -200f, 40f, 0),
    EyeLayer(-4f, -80f, 148f, 1),
    EyeLayer(-2f, -30f, 154f, 2),
    EyeLayer(0f, 24f, 160f, 3),
    EyeLayer(3f, 76f, 50f, 4),
    EyeLayer(4f, 118f, 70f, 5),
    EyeLayer(6f, 160f, 120f, 6),
)

private fun seg(t: Float, a: Float, b: Float) = ((t - a) / (b - a)).coerceIn(0f, 1f)
private fun ease(x: Float) = FastOutSlowInEasing.transform(x)

// 9 s sikl: yig'ilgan → ajraladi → to'r parda yonadi va skanerlanadi → qaytib yig'iladi.
private fun explodeAt(t: Float) = if (t < 0.78f) ease(seg(t, 0.12f, 0.32f)) else 1f - ease(seg(t, 0.78f, 0.94f))
private fun labelAlphaAt(t: Float) = if (t < 0.76f) seg(t, 0.32f, 0.40f) else 1f - seg(t, 0.76f, 0.84f)
private fun glowAt(t: Float) = if (t < 0.72f) seg(t, 0.44f, 0.56f) else 1f - seg(t, 0.72f, 0.84f)

/** Statik kadr (tizim animatsiyalari o'chirilganda): qatlamlar ajralgan, yorliqlar ko'rinadi, skaner yo'q. */
private const val STATIC_FRAME = 0.40f

/**
 * Ko'z olmasi qatlamlarga ajraladigan dekorativ animatsiya; to'r parda (DR tahlil qilinadigan qatlam)
 * yoritiladi va skanerlanadi. Tizimda animatsiyalar o'chirilgan bo'lsa (Accessibility → "Remove
 * animations"), harakatsiz ajralgan kadr ko'rsatiladi. Kadr faqat chizish/qatlam bosqichida o'qiladi —
 * har kadrda qayta kompozitsiya bo'lmaydi. [callout] berilsa (masalan "87%"), to'r parda yonganda unga
 * chiziq bilan ulangan kichik karta chiqadi.
 */
@Composable
fun EyeLayersAnimation(modifier: Modifier = Modifier, callout: String? = null) {
    val context = LocalContext.current
    val animate = remember {
        Settings.Global.getFloat(context.contentResolver, Settings.Global.ANIMATOR_DURATION_SCALE, 1f) > 0f
    }
    val time: State<Float> = if (animate) {
        rememberInfiniteTransition(label = "eyeLayers").animateFloat(
            initialValue = 0f,
            targetValue = 1f,
            animationSpec = infiniteRepeatable(tween(9000, easing = LinearEasing)),
            label = "t",
        )
    } else {
        remember { mutableFloatStateOf(STATIC_FRAME) }
    }
    val desc = stringResource(R.string.result_layers_content_desc)
    val bg = Brush.radialGradient(listOf(MaterialTheme.colorScheme.surface, MaterialTheme.colorScheme.surfaceVariant))

    BoxWithConstraints(
        modifier
            .fillMaxWidth()
            .height(300.dp)
            .clip(RoundedCornerShape(32.dp))
            .background(bg)
            .clearAndSetSemantics { contentDescription = desc },
    ) {
        val unit = maxHeight / 300f
        val centerX = maxWidth * 0.52f

        // Karta o'ng yuqori burchakka bog'langan; chiziq uning ostidagi nuqtadan to'r parda chetiga boradi.
        val calloutTop = unit * 46f
        val calloutEnd = 12.dp
        Canvas(Modifier.matchParentSize()) {
            drawEyeLayers(time.value)
            if (callout != null) {
                val a = glowAt(time.value)
                val from = retinaEdgeAt(time.value)
                val to = Offset(size.width - (calloutEnd + 44.dp).toPx(), (calloutTop + 30.dp).toPx())
                drawLine(Mint.copy(alpha = a), from, to, strokeWidth = 1.5.dp.toPx())
                drawCircle(Mint.copy(alpha = a), 3.5.dp.toPx(), from)
            }
        }

        val pill = MaterialTheme.colorScheme.surface
        val onPill = MaterialTheme.colorScheme.onSurface
        @Composable
        fun label(res: Int, designX: Float, designY: Float, highlight: Boolean = false) {
            Text(
                stringResource(res),
                fontSize = 10.sp,
                fontWeight = if (highlight) FontWeight.Bold else FontWeight.SemiBold,
                color = if (highlight) Mint else onPill,
                maxLines = 1,
                modifier = Modifier
                    .offset(x = centerX + unit * (designX - 200f), y = unit * designY)
                    .graphicsLayer {
                        translationX = -size.width / 2f
                        alpha = labelAlphaAt(time.value)
                    }
                    .clip(CircleShape)
                    .background(if (highlight) Ink else pill)
                    .padding(horizontal = 9.dp, vertical = 4.dp),
            )
        }
        label(R.string.result_layer_cornea, 64f, 22f)
        label(R.string.result_layer_lens, 140f, 22f)
        label(R.string.result_layer_choroid, 222f, 22f)
        label(R.string.result_layer_nerve, 322f, 22f)
        label(R.string.result_layer_iris, 100f, 262f)
        label(R.string.result_layer_sclera, 182f, 262f)
        label(R.string.result_layer_retina, 266f, 262f, highlight = true)

        if (callout != null) {
            Row(
                Modifier
                    .align(Alignment.TopEnd)
                    .offset(x = -calloutEnd, y = calloutTop)
                    .graphicsLayer { alpha = glowAt(time.value) }
                    .clip(RoundedCornerShape(14.dp))
                    .background(pill)
                    .padding(horizontal = 10.dp, vertical = 6.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(6.dp),
            ) {
                Text(callout, color = onPill, fontSize = 16.sp, fontWeight = FontWeight.ExtraBold, maxLines = 1)
                Text(
                    stringResource(R.string.result_callout_caption),
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    fontSize = 10.sp,
                    maxLines = 1,
                )
            }
        }
    }
}

/** To'r parda ellipsining yuqori-o'ng chetidagi nuqta — [drawEyeLayers] bilan bir xil proyeksiya. */
private fun DrawScope.retinaEdgeAt(t: Float): Offset {
    val p = explodeAt(t)
    val u = size.height / 300f
    val l = EyeLayers[1]
    val z = l.z0 + (l.z1 - l.z0) * p
    val persp = 1400f / (1400f - z)
    val theta = Math.toRadians(50.0 * p)
    val x = size.width * 0.52f - sin(theta).toFloat() * z * u * persp
    val w = l.d * u * persp * cos(theta).toFloat()
    val h = l.d * u * persp * cos(Math.toRadians(8.0 * p)).toFloat()
    return Offset(x + w / 2f * 0.5f, size.height / 2f - h / 2f * 0.866f) // -60° burchakdagi nuqta
}

/** Qatlamlarni oddiy proyeksiyada chizadi: Y o'qi atrofida 50° burilish + yengil perspektiva. */
private fun DrawScope.drawEyeLayers(t: Float) {
    val p = explodeAt(t)
    val u = size.height / 300f
    val cx = size.width * 0.52f
    val cy = size.height / 2f
    val theta = Math.toRadians(50.0 * p)
    val sinT = sin(theta).toFloat()
    val cosT = cos(theta).toFloat()
    val tilt = cos(Math.toRadians(8.0 * p)).toFloat()
    for (l in EyeLayers) {
        val z = l.z0 + (l.z1 - l.z0) * p
        val persp = 1400f / (1400f - z)
        val w = l.d * u * persp * cosT
        val h = l.d * u * persp * tilt
        val x = cx - sinT * z * u * persp
        drawLayer(l.kind, Rect(Offset(x - w / 2f, cy - h / 2f), Size(w, h)), t, u)
    }
}

private fun DrawScope.drawLayer(kind: Int, r: Rect, t: Float, u: Float) {
    val rad = maxOf(r.width, r.height) / 2f
    fun at(fx: Float, fy: Float) = Offset(r.left + fx * r.width, r.top + fy * r.height)
    fun radial(vararg stops: Pair<Float, Color>, center: Offset = r.center, radius: Float = rad) =
        Brush.radialGradient(colorStops = stops, center = center, radius = radius.coerceAtLeast(0.01f))

    when (kind) {
        0 -> drawOval(radial(0f to Color(0xFFF7E7B5), 1f to Color(0xFFD9B86A)), r.topLeft, r.size)
        1 -> {
            drawOval(radial(0f to Color(0xFFFFC46B), 0.45f to Color(0xFFF59A3A), 1f to Color(0xFFE0701F)), r.topLeft, r.size)
            clipPath(Path().apply { addOval(r) }) {
                val vessel = Color(0xFFB8321C)
                val disc = at(0.61f, 0.5f)
                listOf(
                    at(0.40f, 0.36f) to at(0.18f, 0.31f),
                    at(0.40f, 0.64f) to at(0.19f, 0.73f),
                    at(0.66f, 0.30f) to at(0.73f, 0.12f),
                    at(0.68f, 0.70f) to at(0.76f, 0.88f),
                ).forEach { (c, e) ->
                    drawPath(
                        Path().apply { moveTo(disc.x, disc.y); quadraticTo(c.x, c.y, e.x, e.y) },
                        vessel,
                        style = Stroke(width = 2f * u, cap = StrokeCap.Round),
                    )
                }
                drawOval(Color(0xFFFFE7B0), Offset(disc.x - 0.05f * r.width, disc.y - 0.05f * r.height), Size(0.1f * r.width, 0.1f * r.height))
                if (t in 0.46f..0.705f) {
                    val band = 0.4f * r.height
                    val top = r.top - band + seg(t, 0.46f, 0.70f) * (r.height + band)
                    drawRect(
                        Brush.verticalGradient(
                            0f to Mint.copy(alpha = 0f), 0.5f to Mint.copy(alpha = 0.85f), 1f to Mint.copy(alpha = 0f),
                            startY = top, endY = top + band,
                        ),
                        Offset(r.left, top), Size(r.width, band),
                    )
                }
            }
            val g = glowAt(t)
            if (g > 0f) {
                val i1 = r.inflate(3f * u)
                val i2 = r.inflate(9f * u)
                drawOval(Mint.copy(alpha = 0.6f * g), i1.topLeft, i1.size, style = Stroke(5f * u))
                drawOval(Mint.copy(alpha = 0.22f * g), i2.topLeft, i2.size, style = Stroke(9f * u))
            }
        }
        2 -> drawOval(radial(0f to Color(0xFFC2412C), 0.7f to Color(0xFF8E1F16), 1f to Color(0xFF5E120D)), r.topLeft, r.size)
        3 -> drawOval(
            radial(0f to Color.White, 0.45f to Color(0xFFF1F3F4), 1f to Color(0xFFCBD5DC), center = at(0.38f, 0.34f), radius = rad * 1.2f),
            r.topLeft, r.size,
        )
        4 -> {
            drawOval(radial(0f to Color.White.copy(alpha = 0.95f), 1f to Color(0x8CBEE1F0)), r.topLeft, r.size)
            drawOval(Color(0x9978AAC8), r.topLeft, r.size, style = Stroke(1f * u))
        }
        5 -> drawOval(
            radial(0f to Color(0xFF111111), 0.26f to Color(0xFF111111), 0.30f to Color(0xFF3E7F5E), 0.55f to Color(0xFF2F9A86), 1f to Color(0xFF1F5E52)),
            r.topLeft, r.size,
        )
        else -> {
            drawOval(
                radial(
                    0f to Color.White.copy(alpha = 0.9f), 0.06f to Color.White.copy(alpha = 0.9f),
                    0.18f to Color.White.copy(alpha = 0.12f), 0.6f to Color.White.copy(alpha = 0f),
                    center = at(0.36f, 0.30f),
                ),
                r.topLeft, r.size,
            )
            drawOval(Color(0x8C8CBED7), r.topLeft, r.size, style = Stroke(1.5f * u))
        }
    }
}

// ---- Qaror kapsulasi -------------------------------------------------------

/**
 * Asosiy natija: holat chipi (svetofor rangi + ikonka + so'z), qaror matni, ICDR qatori va
 * referable DR ehtimoli o'lchagichi. Svetofor ma'nosi chipda saqlanadi; kapsula foni brend gradienti.
 */
@Composable
fun VerdictCapsule(result: PredictResponse, modifier: Modifier = Modifier) {
    val ungradable = isUngradableDecision(result.decision)
    val desc = if (ungradable) {
        stringResource(R.string.result_content_desc_ungradable, result.decisionText)
    } else {
        stringResource(R.string.result_content_desc_graded, result.decisionText, spokenProbability(result.probability))
    }
    val (chipBg, chipFg, chipText) = statusChip(result.decision)

    Row(
        modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(34.dp))
            .background(Brush.linearGradient(listOf(HeroTeal, HeroBlue)))
            .padding(22.dp)
            .semantics { contentDescription = desc },
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(14.dp),
    ) {
        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Row(
                Modifier.clip(CircleShape).background(chipBg).padding(horizontal = 11.dp, vertical = 5.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(6.dp),
            ) {
                Icon(decisionIcon(result.decision), contentDescription = null, tint = chipFg, modifier = Modifier.size(14.dp))
                Text(chipText, color = chipFg, fontSize = 11.sp, fontWeight = FontWeight.Bold, letterSpacing = 0.8.sp)
            }
            Text(result.decisionText, color = Ink, fontSize = 21.sp, fontWeight = FontWeight.Bold, lineHeight = 25.sp)
            Text(
                if (ungradable) stringResource(R.string.result_ungradable) else "ICDR ${result.icdrGrade} — ${result.gradeLabel}",
                color = Color(0xFF0F2A4A),
                style = MaterialTheme.typography.bodyMedium,
            )
        }
        ProbabilityGauge(if (ungradable) null else result.probability)
    }
}

/** Qaror chipi: fon, matn rangi va qisqa yorliq (natija kapsulasi va tarix ro'yxati uchun umumiy). */
@Composable
internal fun statusChip(decision: String): Triple<Color, Color, String> = when (decision) {
    "REFER" -> Triple(TrafficRedContainer, TrafficRed, stringResource(R.string.result_status_refer))
    "NO_REFER" -> Triple(TrafficGreenContainer, OnTrafficGreenContainer, stringResource(R.string.result_status_no_refer))
    else -> Triple(Color(0xFFE6EAF0), TrafficGrey, stringResource(R.string.result_status_ungradable))
}

@Composable
private fun ProbabilityGauge(probability: Double?) {
    Box(Modifier.size(96.dp), contentAlignment = Alignment.Center) {
        Canvas(Modifier.size(96.dp)) {
            val sw = 10.dp.toPx()
            val tl = Offset(sw / 2f, sw / 2f)
            val sz = Size(size.width - sw, size.height - sw)
            drawArc(Color.White.copy(alpha = 0.28f), 0f, 360f, false, tl, sz, style = Stroke(sw))
            if (probability != null) {
                drawArc(Color.White, -90f, (probability.coerceIn(0.0, 1.0) * 360).toFloat(), false, tl, sz, style = Stroke(sw, cap = StrokeCap.Round))
            }
        }
        Column(
            Modifier.size(76.dp).clip(CircleShape).background(Ink),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.Center,
        ) {
            Text(probability?.let { formatProbabilityPercent(it) } ?: "—", color = Color.White, fontSize = 22.sp, fontWeight = FontWeight.ExtraBold)
            Text(stringResource(R.string.result_probability_short), color = Color(0xFFA9C4D8), fontSize = 10.sp, maxLines = 1)
        }
    }
}

// ---- Surat + plitkalar -----------------------------------------------------

/** Chapda yuborilgan surat (bo'lsa), o'ngda sifat va model plitkalari. */
@Composable
fun PhotoAndTiles(photo: Bitmap?, result: PredictResponse) {
    val gap = Arrangement.spacedBy(12.dp)
    if (photo != null) {
        Row(Modifier.fillMaxWidth().height(260.dp), horizontalArrangement = gap) {
            PhotoTile(photo, result.eye, Modifier.weight(1f).fillMaxHeight())
            Column(Modifier.weight(1f), verticalArrangement = gap) {
                QualityTile(result, Modifier.weight(1f).fillMaxWidth())
                ModelTile(result, Modifier.weight(1f).fillMaxWidth())
            }
        }
    } else {
        Row(Modifier.fillMaxWidth().height(130.dp), horizontalArrangement = gap) {
            QualityTile(result, Modifier.weight(1f).fillMaxHeight())
            ModelTile(result, Modifier.weight(1f).fillMaxHeight())
        }
    }
}

@Composable
private fun PhotoTile(photo: Bitmap, eye: String?, modifier: Modifier) {
    val image = remember(photo) { photo.asImageBitmap() }
    Box(modifier.clip(RoundedCornerShape(28.dp))) {
        Image(
            bitmap = image,
            contentDescription = stringResource(R.string.result_original_image_content_desc),
            contentScale = ContentScale.Crop,
            modifier = Modifier.matchParentSize(),
        )
        Column(
            Modifier
                .align(Alignment.BottomStart)
                .padding(12.dp)
                .fillMaxWidth()
                .clip(RoundedCornerShape(18.dp))
                .background(Color.Black.copy(alpha = 0.55f))
                .padding(horizontal = 12.dp, vertical = 10.dp),
        ) {
            Text(stringResource(R.string.result_original_image), color = Color.White, fontSize = 14.sp, fontWeight = FontWeight.SemiBold)
            Text(eyeShortLabel(eye), color = Color(0xFFD5DEE8), fontSize = 12.sp)
        }
    }
}

@Composable
private fun QualityTile(result: PredictResponse, modifier: Modifier) =
    InfoTile(modifier, Icons.Filled.CheckCircle, result.quality, stringResource(R.string.result_image_quality), dark = false)

@Composable
private fun ModelTile(result: PredictResponse, modifier: Modifier) =
    InfoTile(modifier, Icons.Filled.Cloud, modelDisplayName(result.modelVersion), stringResource(R.string.result_model), dark = true)

@Composable
private fun InfoTile(modifier: Modifier, icon: ImageVector, value: String, caption: String, dark: Boolean) {
    Column(
        modifier
            .clip(RoundedCornerShape(28.dp))
            .background(if (dark) Ink else MaterialTheme.colorScheme.surface)
            .padding(16.dp),
        verticalArrangement = Arrangement.SpaceBetween,
    ) {
        Box(
            Modifier
                .size(36.dp)
                .clip(CircleShape)
                .background(if (dark) Color.White.copy(alpha = 0.12f) else MaterialTheme.colorScheme.primaryContainer.copy(alpha = 0.6f)),
            contentAlignment = Alignment.Center,
        ) {
            Icon(icon, contentDescription = null, tint = if (dark) Mint else MaterialTheme.colorScheme.primary, modifier = Modifier.size(18.dp))
        }
        Column {
            Text(
                value,
                fontSize = 15.sp,
                fontWeight = FontWeight.SemiBold,
                lineHeight = 19.sp,
                color = if (dark) Color.White else MaterialTheme.colorScheme.onSurface,
                maxLines = 2,
                overflow = TextOverflow.Ellipsis,
            )
            Text(caption, fontSize = 12.sp, color = if (dark) Color(0xFFA9C4D8) else MaterialTheme.colorScheme.onSurfaceVariant)
        }
    }
}

// ---- ICDR shkalasi va keyingi qadam --------------------------------------

/** ICDR 0–4 chiplari; joriy bosqich ajratilgan, 2+ (referable) yengil tonlangan. Baholab bo'lmasa hech biri tanlanmaydi. */
@Composable
fun IcdrScaleCard(result: PredictResponse) {
    val selected = if (isUngradableDecision(result.decision)) -1 else result.icdrGrade
    SectionCard(stringResource(R.string.result_icdr_scale_title)) {
        // Tanlangan bosqich kapsulada matn bilan aytilgan — chiplar ekran o'quvchi uchun takrorlanmaydi.
        Row(Modifier.fillMaxWidth().clearAndSetSemantics { }, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            for (n in 0..4) {
                val on = n == selected
                val bg = when {
                    on -> Ink
                    n >= 2 -> MaterialTheme.colorScheme.primaryContainer.copy(alpha = 0.45f)
                    else -> MaterialTheme.colorScheme.surfaceVariant
                }
                Box(
                    Modifier.weight(1f).height(60.dp).clip(RoundedCornerShape(20.dp)).background(bg),
                    contentAlignment = Alignment.Center,
                ) {
                    Text("$n", fontSize = 20.sp, fontWeight = FontWeight.Bold, color = if (on) Mint else MaterialTheme.colorScheme.onSurface)
                }
            }
        }
        Text(
            stringResource(R.string.result_icdr_scale_note),
            style = MaterialTheme.typography.bodyMedium,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
    }
}

/** Keyingi qadam tavsiyasi + (REFER bo'lsa) yaqin oftalmologni topish va ulashish tugmalari. */
@Composable
fun NextStepCard(decision: String, onFindDoctor: () -> Unit, onShare: () -> Unit) {
    val text = when (decision) {
        "REFER" -> stringResource(R.string.result_recommendation_refer)
        "NO_REFER" -> stringResource(R.string.result_recommendation_no_refer)
        else -> stringResource(R.string.result_recommendation_ungradable)
    }
    val colors = ButtonDefaults.buttonColors(
        containerColor = MaterialTheme.colorScheme.inverseSurface,
        contentColor = MaterialTheme.colorScheme.inverseOnSurface,
    )
    Column(
        Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(28.dp))
            .background(MaterialTheme.colorScheme.surface)
            .padding(20.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp),
    ) {
        Text(text, style = MaterialTheme.typography.bodyLarge, color = MaterialTheme.colorScheme.onSurface)
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            if (decision == "REFER") {
                Button(onClick = onFindDoctor, modifier = Modifier.weight(1f).height(52.dp), shape = CircleShape, colors = colors) {
                    Icon(Icons.Filled.Place, contentDescription = null, modifier = Modifier.size(18.dp))
                    Spacer(Modifier.width(8.dp))
                    Text(stringResource(R.string.result_find_doctor_button), fontSize = 14.sp, fontWeight = FontWeight.SemiBold, maxLines = 2)
                }
            } else {
                Spacer(Modifier.weight(1f))
            }
            Button(
                onClick = onShare,
                modifier = Modifier.size(52.dp),
                shape = CircleShape,
                colors = colors,
                contentPadding = PaddingValues(0.dp),
            ) {
                Icon(Icons.Filled.Share, contentDescription = stringResource(R.string.result_share_button), modifier = Modifier.size(20.dp))
            }
        }
    }
}
