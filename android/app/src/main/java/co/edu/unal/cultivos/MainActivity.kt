package co.edu.unal.cultivos

import android.net.Uri
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.BackHandler
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.annotation.DrawableRes
import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.slideInVertically
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Switch
import androidx.compose.material3.SwitchDefaults
import androidx.compose.material3.Text
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.rotate
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.content.FileProvider
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import java.io.File

private val Forest = Color(0xFF1F4D2B)
private val Leaf = Color(0xFF4C8C3A)
private val Sprout = Color(0xFF9CCB5C)
private val Soil = Color(0xFF6B4A2E)
private val Wheat = Color(0xFFE9C46A)
private val Cream = Color(0xFFF7F3E6)
private val Paper = Color(0xFFFFFDF7)
private val Blight = Color(0xFFB5502F)
private val Ink = Color(0xFF2A2A22)

private val LogoSize = 88.dp
private const val LOGO_VIEWPORT = 108f
private const val LOGO_SOIL_TOP = 80f
private val LOGO_FURROWS = listOf(91f, 100f)

private val CropIcons = linkedMapOf(
  "Manzano" to R.drawable.ic_crop_apple,
  "Arándano" to R.drawable.ic_crop_blueberry,
  "Cerezo" to R.drawable.ic_crop_cherry,
  "Maíz" to R.drawable.ic_crop_corn,
  "Vid" to R.drawable.ic_crop_grape,
  "Naranjo" to R.drawable.ic_crop_orange,
  "Durazno" to R.drawable.ic_crop_peach,
  "Pimentón" to R.drawable.ic_crop_pepper,
  "Papa" to R.drawable.ic_crop_potato,
  "Frambuesa" to R.drawable.ic_crop_raspberry,
  "Soya" to R.drawable.ic_crop_soy,
  "Calabaza" to R.drawable.ic_crop_pumpkin,
  "Fresa" to R.drawable.ic_crop_strawberry,
  "Tomate" to R.drawable.ic_crop_tomato,
)

private fun cropIcon(crop: String) = CropIcons[crop] ?: R.drawable.ic_leaf

class MainActivity : ComponentActivity() {
  override fun onCreate(savedInstanceState: Bundle?) {
    super.onCreate(savedInstanceState)
    enableEdgeToEdge()
    val prefs = Prefs(this)
    setContent {
      MaterialTheme(
        colorScheme = lightColorScheme(
          primary = Leaf,
          onPrimary = Color.White,
          secondary = Soil,
          background = Cream,
          surface = Paper,
          error = Blight,
        ),
      ) {
        var showSettings by rememberSaveable { mutableStateOf(false) }
        BackHandler(showSettings) { showSettings = false }
        AnimatedContent(showSettings, transitionSpec = { fadeIn(tween(250)) togetherWith fadeOut(tween(200)) }, label = "screen") {
          if (it) SettingsScreen(prefs) { showSettings = false }
          else DiagnosisScreen(prefs, onSettings = { showSettings = true })
        }
      }
    }
  }
}

@Composable
private fun Ic(@DrawableRes id: Int, size: Dp = 24.dp, modifier: Modifier = Modifier) {
  Image(painterResource(id), null, modifier.size(size))
}

@Composable
fun DiagnosisScreen(prefs: Prefs, onSettings: () -> Unit, vm: DiagnosisViewModel = viewModel()) {
  val state by vm.state.collectAsStateWithLifecycle()
  val context = LocalContext.current
  val photoUri = remember {
    val file = File(context.cacheDir, "photos/leaf.jpg").apply { parentFile?.mkdirs() }
    FileProvider.getUriForFile(context, "${context.packageName}.files", file)
  }
  val camera = rememberLauncherForActivityResult(ActivityResultContracts.TakePicture()) { ok ->
    if (ok) vm.analyze(photoUri)
  }
  val gallery = rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia()) { uri: Uri? ->
    uri?.let(vm::analyze)
  }
  val enabled = !state.loadingModel && !state.busy

  Column(
    Modifier
      .fillMaxSize()
      .background(Cream)
      .verticalScroll(rememberScrollState()),
  ) {
    Header(onSettings)
    Column(
      Modifier
        .padding(horizontal = 16.dp)
        .navigationBarsPadding()
        .padding(top = 16.dp, bottom = 24.dp),
      verticalArrangement = Arrangement.spacedBy(16.dp),
    ) {
      ActionCard(
        enabled = enabled,
        onCamera = { camera.launch(photoUri) },
        onGallery = { gallery.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly)) },
      )

      if (state.photo == null && !state.busy && prefs.showTips.value) TipsCard()

      state.photo?.let { PhotoFrame(it.asImageBitmap(), state.busy) }
      if (state.loadingModel) LoadingRow("Preparando el modelo…")
      if (state.busy && state.photo == null) LoadingRow("Analizando la hoja…")
      state.error?.let { ErrorBox(it) }

      AnimatedVisibility(
        visible = state.diagnosis != null,
        enter = fadeIn(tween(400)) + slideInVertically(tween(400)) { it / 4 },
      ) {
        state.diagnosis?.let {
          DiagnosisCard(it, state.disclaimer, prefs.showAlternatives.value, prefs.showTiming.value)
        }
      }

      CropStrip()
    }
  }
}

@Composable
private fun Header(onSettings: () -> Unit) {
  Box(
    Modifier
      .fillMaxWidth()
      .clip(RoundedCornerShape(bottomStart = 28.dp, bottomEnd = 28.dp))
      .background(Forest),
  ) {
    Canvas(Modifier.matchParentSize()) {
      val scale = LogoSize.toPx() / LOGO_VIEWPORT
      val soilTop = size.height - (LOGO_VIEWPORT - LOGO_SOIL_TOP) * scale
      drawLeaf(Offset(size.width * 0.88f, soilTop * 0.42f), 64.dp.toPx(), -35f, Leaf.copy(alpha = 0.35f))
      drawLeaf(Offset(size.width * 0.74f, soilTop * 0.22f), 34.dp.toPx(), 40f, Sprout.copy(alpha = 0.18f))
      drawRect(Soil, Offset(0f, soilTop), androidx.compose.ui.geometry.Size(size.width, size.height - soilTop))
      LOGO_FURROWS.forEach { y ->
        val fy = size.height - (LOGO_VIEWPORT - y) * scale
        drawLine(Wheat, Offset(LogoSize.toPx(), fy), Offset(size.width, fy), 2f * scale, StrokeCap.Round)
      }
      val logoEnd = 16.dp.toPx() + LogoSize.toPx()
      var x = logoEnd + 28.dp.toPx()
      while (x < size.width - 12.dp.toPx()) {
        drawSprout(Offset(x, soilTop + 1.dp.toPx()), 6.dp.toPx())
        x += 34.dp.toPx()
      }
    }
    Column(Modifier.statusBarsPadding()) {
      Row(
        Modifier
          .fillMaxWidth()
          .padding(top = 4.dp, end = 8.dp),
        horizontalArrangement = Arrangement.End,
      ) {
        Box(
          Modifier
            .clip(CircleShape)
            .clickable(onClick = onSettings)
            .padding(10.dp),
        ) { Ic(R.drawable.ic_settings, 26.dp) }
      }
      Row {
        Image(
          painterResource(R.drawable.ic_launcher),
          "Logo",
          Modifier
            .padding(start = 16.dp)
            .size(LogoSize),
        )
        Column(
          Modifier
            .padding(start = 12.dp, end = 16.dp)
            .height(LogoSize * ((LOGO_SOIL_TOP - 16f) / LOGO_VIEWPORT)),
          verticalArrangement = Arrangement.Center,
        ) {
          Text("Diagnóstico de cultivos", color = Color.White, fontSize = 21.sp, fontWeight = FontWeight.Bold, lineHeight = 24.sp)
          Text("Sanidad vegetal en tu bolsillo", color = Sprout, fontSize = 13.sp)
        }
      }
    }
  }
}

@Composable
private fun ActionCard(enabled: Boolean, onCamera: () -> Unit, onGallery: () -> Unit) {
  Column(
    Modifier
      .fillMaxWidth()
      .background(Paper, RoundedCornerShape(20.dp))
      .border(1.dp, Sprout.copy(alpha = 0.5f), RoundedCornerShape(20.dp))
      .padding(16.dp),
    verticalArrangement = Arrangement.spacedBy(12.dp),
  ) {
    Text("Revisa una hoja", fontWeight = FontWeight.SemiBold, color = Forest, fontSize = 17.sp)
    Row(horizontalArrangement = Arrangement.spacedBy(10.dp), modifier = Modifier.fillMaxWidth()) {
      Button(
        onClick = onCamera,
        enabled = enabled,
        shape = RoundedCornerShape(14.dp),
        colors = ButtonDefaults.buttonColors(containerColor = Leaf),
        modifier = Modifier
          .weight(1f)
          .height(52.dp),
      ) {
        Ic(R.drawable.ic_camera, 24.dp)
        Spacer(Modifier.width(8.dp))
        Text("Tomar foto", fontWeight = FontWeight.SemiBold)
      }
      OutlinedButton(
        onClick = onGallery,
        enabled = enabled,
        shape = RoundedCornerShape(14.dp),
        colors = ButtonDefaults.outlinedButtonColors(contentColor = Soil),
        modifier = Modifier
          .weight(1f)
          .height(52.dp),
      ) {
        Ic(R.drawable.ic_gallery, 24.dp)
        Spacer(Modifier.width(8.dp))
        Text("Galería", fontWeight = FontWeight.SemiBold)
      }
    }
  }
}

@Composable
private fun TipsCard() {
  Column(
    Modifier
      .fillMaxWidth()
      .background(Wheat.copy(alpha = 0.22f), RoundedCornerShape(20.dp))
      .padding(16.dp),
    verticalArrangement = Arrangement.spacedBy(10.dp),
  ) {
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
      Ic(R.drawable.ic_hat, 28.dp)
      Text("Para un buen diagnóstico", fontWeight = FontWeight.SemiBold, color = Soil)
    }
    Tip(R.drawable.ic_leaf, "Una sola hoja, centrada y llenando el cuadro.")
    Tip(R.drawable.ic_sun, "Luz natural pareja, sin sombras fuertes ni flash.")
    Tip(R.drawable.ic_magnifier, "Enfoca el lado con manchas o lesiones.")
    Tip(R.drawable.ic_board, "Un fondo liso ayuda: papel, tabla o la palma de la mano.")
  }
}

@Composable
private fun Tip(@DrawableRes icon: Int, text: String) {
  Row(horizontalArrangement = Arrangement.spacedBy(12.dp), verticalAlignment = Alignment.CenterVertically) {
    Ic(icon, 24.dp)
    Text(text, fontSize = 14.sp, color = Ink)
  }
}

@Composable
private fun PhotoFrame(bitmap: ImageBitmap, busy: Boolean) {
  Box(
    Modifier
      .fillMaxWidth()
      .aspectRatio(1f)
      .clip(RoundedCornerShape(24.dp))
      .border(3.dp, Brush.linearGradient(listOf(Sprout, Wheat)), RoundedCornerShape(24.dp)),
  ) {
    Image(bitmap, "Foto analizada", contentScale = ContentScale.Crop, modifier = Modifier.fillMaxSize())
    Canvas(Modifier.fillMaxSize()) {
      val inset = size.minDimension * 0.06f
      val len = size.minDimension * 0.12f
      val stroke = 4.dp.toPx()
      listOf(
        Offset(inset, inset) to Offset(1f, 1f),
        Offset(size.width - inset, inset) to Offset(-1f, 1f),
        Offset(inset, size.height - inset) to Offset(1f, -1f),
        Offset(size.width - inset, size.height - inset) to Offset(-1f, -1f),
      ).forEach { (p, d) ->
        drawLine(Color.White, p, Offset(p.x + len * d.x, p.y), stroke, StrokeCap.Round)
        drawLine(Color.White, p, Offset(p.x, p.y + len * d.y), stroke, StrokeCap.Round)
      }
    }
    if (busy) {
      Box(
        Modifier
          .fillMaxSize()
          .background(Forest.copy(alpha = 0.55f)),
        contentAlignment = Alignment.Center,
      ) {
        Column(horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(10.dp)) {
          CircularProgressIndicator(color = Sprout)
          Text("Analizando la hoja…", color = Color.White)
        }
      }
    }
  }
}

@Composable
private fun LoadingRow(text: String) {
  Row(
    Modifier.fillMaxWidth(),
    horizontalArrangement = Arrangement.Center,
    verticalAlignment = Alignment.CenterVertically,
  ) {
    CircularProgressIndicator(color = Leaf, strokeWidth = 3.dp, modifier = Modifier.size(22.dp))
    Spacer(Modifier.width(10.dp))
    Text(text, color = Soil)
  }
}

@Composable
private fun ErrorBox(text: String) {
  Row(
    Modifier
      .fillMaxWidth()
      .background(Blight.copy(alpha = 0.10f), RoundedCornerShape(14.dp))
      .padding(14.dp),
    horizontalArrangement = Arrangement.spacedBy(10.dp),
  ) {
    Ic(R.drawable.ic_warning, 22.dp)
    Text(text, color = Blight)
  }
}

@Composable
private fun DiagnosisCard(diagnosis: Diagnosis, disclaimer: String, showAlternatives: Boolean, showTiming: Boolean) {
  val best = diagnosis.top.first()
  val healthy = best.leafClass.healthy
  val accent = if (healthy) Leaf else Blight
  val low = best.probability < LOW_CONFIDENCE

  Column(
    Modifier
      .fillMaxWidth()
      .background(Paper, RoundedCornerShape(24.dp))
      .border(1.dp, accent.copy(alpha = 0.35f), RoundedCornerShape(24.dp)),
  ) {
    Row(
      Modifier
        .fillMaxWidth()
        .background(
          Brush.horizontalGradient(listOf(accent.copy(alpha = 0.16f), Color.Transparent)),
          RoundedCornerShape(topStart = 24.dp, topEnd = 24.dp),
        )
        .padding(16.dp),
      verticalAlignment = Alignment.CenterVertically,
      horizontalArrangement = Arrangement.spacedBy(14.dp),
    ) {
      ConfidenceGauge(best.probability, accent)
      Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Row(
          Modifier
            .background(accent, RoundedCornerShape(50))
            .padding(start = 4.dp, end = 10.dp, top = 3.dp, bottom = 3.dp),
          verticalAlignment = Alignment.CenterVertically,
          horizontalArrangement = Arrangement.spacedBy(6.dp),
        ) {
          Box(
            Modifier
              .size(20.dp)
              .background(Paper, CircleShape),
            contentAlignment = Alignment.Center,
          ) { Ic(if (healthy) R.drawable.ic_healthy else R.drawable.ic_disease, 16.dp) }
          Text(
            if (healthy) "Hoja sana" else "Enfermedad detectada",
            color = Color.White,
            fontSize = 12.sp,
            fontWeight = FontWeight.SemiBold,
          )
        }
        Text(best.leafClass.name, fontSize = 20.sp, fontWeight = FontWeight.Bold, color = Ink)
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
          Ic(cropIcon(best.leafClass.crop), 18.dp)
          Text(best.leafClass.crop, color = Soil, fontSize = 14.sp)
        }
      }
    }

    Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
      if (low) {
        Row(
          Modifier
            .fillMaxWidth()
            .background(Wheat.copy(alpha = 0.30f), RoundedCornerShape(12.dp))
            .padding(12.dp),
          horizontalArrangement = Arrangement.spacedBy(10.dp),
          verticalAlignment = Alignment.CenterVertically,
        ) {
          Ic(R.drawable.ic_cloud, 26.dp)
          Text("Confianza baja. Toma otra foto de una sola hoja, de cerca y con buena luz.", color = Soil, fontSize = 14.sp)
        }
      }
      best.leafClass.agent?.let { InfoBlock(R.drawable.ic_microbe, "Agente causal", it) }
      InfoBlock(if (healthy) R.drawable.ic_sprout else R.drawable.ic_sprayer, "Qué hacer en el cultivo", best.leafClass.advice)

      if (showAlternatives) {
        Text("Otras posibilidades", fontWeight = FontWeight.SemiBold, color = Forest)
        diagnosis.top.forEach { ProbabilityRow(it) }
      }

      Row(
        Modifier
          .fillMaxWidth()
          .background(Cream, RoundedCornerShape(12.dp))
          .padding(12.dp),
        horizontalArrangement = Arrangement.spacedBy(10.dp),
      ) {
        Ic(R.drawable.ic_info, 20.dp)
        Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
          Text(disclaimer, fontSize = 12.sp, color = Ink.copy(alpha = 0.7f))
          if (showTiming) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(4.dp)) {
              Ic(R.drawable.ic_bolt, 16.dp)
              Text(
                "Analizada en el teléfono en ${diagnosis.inferenceMs} ms",
                fontSize = 12.sp,
                color = Leaf,
                fontWeight = FontWeight.Medium,
              )
            }
          }
        }
      }
    }
  }
}

@Composable
private fun ConfidenceGauge(value: Float, color: Color) {
  val animated by animateFloatAsState(value, tween(900), label = "gauge")
  Box(Modifier.size(78.dp), contentAlignment = Alignment.Center) {
    Canvas(Modifier.fillMaxSize()) {
      val stroke = Stroke(8.dp.toPx(), cap = StrokeCap.Round)
      drawArc(color.copy(alpha = 0.15f), 135f, 270f, false, style = stroke)
      drawArc(color, 135f, 270f * animated, false, style = stroke)
    }
    Column(horizontalAlignment = Alignment.CenterHorizontally) {
      Text("${(animated * 100).toInt()}%", fontWeight = FontWeight.Bold, fontSize = 18.sp, color = color)
      Text("confianza", fontSize = 9.sp, color = Ink.copy(alpha = 0.6f))
    }
  }
}

@Composable
private fun InfoBlock(@DrawableRes icon: Int, title: String, body: String) {
  Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
    Box(
      Modifier
        .size(40.dp)
        .background(Sprout.copy(alpha = 0.22f), CircleShape),
      contentAlignment = Alignment.Center,
    ) { Ic(icon, 26.dp) }
    Column(Modifier.weight(1f)) {
      Text(title, fontWeight = FontWeight.SemiBold, color = Forest, fontSize = 14.sp)
      Text(body, fontSize = 14.sp, color = Ink)
    }
  }
}

@Composable
private fun ProbabilityRow(p: Prediction) {
  val animated by animateFloatAsState(p.probability, tween(800), label = "bar")
  val color = if (p.leafClass.healthy) Leaf else Blight
  Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
    Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
      Ic(cropIcon(p.leafClass.crop), 18.dp)
      Spacer(Modifier.width(6.dp))
      Text(p.leafClass.name, fontSize = 13.sp, color = Ink, modifier = Modifier.weight(1f))
      Text("${"%.1f".format(p.probability * 100)} %", fontSize = 13.sp, fontWeight = FontWeight.SemiBold, color = color)
    }
    Box(
      Modifier
        .fillMaxWidth()
        .height(8.dp)
        .background(Sprout.copy(alpha = 0.18f), RoundedCornerShape(50)),
    ) {
      Box(
        Modifier
          .fillMaxWidth(animated.coerceIn(0.02f, 1f))
          .height(8.dp)
          .background(Brush.horizontalGradient(listOf(color.copy(alpha = 0.6f), color)), RoundedCornerShape(50)),
      )
    }
  }
}

@Composable
private fun CropStrip() {
  Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
    Text("Cultivos que reconoce", fontWeight = FontWeight.SemiBold, color = Soil, fontSize = 14.sp)
    Row(
      Modifier.horizontalScroll(rememberScrollState()),
      horizontalArrangement = Arrangement.spacedBy(8.dp),
    ) {
      CropIcons.forEach { (crop, icon) ->
        Column(
          Modifier
            .width(76.dp)
            .background(Paper, RoundedCornerShape(16.dp))
            .border(1.dp, Wheat.copy(alpha = 0.6f), RoundedCornerShape(16.dp))
            .padding(vertical = 10.dp),
          horizontalAlignment = Alignment.CenterHorizontally,
          verticalArrangement = Arrangement.spacedBy(4.dp),
        ) {
          Ic(icon, 32.dp)
          Text(crop, fontSize = 11.sp, color = Ink, textAlign = TextAlign.Center)
        }
      }
    }
  }
}

@Composable
private fun SettingsScreen(prefs: Prefs, onBack: () -> Unit) {
  val context = LocalContext.current
  val version = remember {
    runCatching { context.packageManager.getPackageInfo(context.packageName, 0).versionName }.getOrNull() ?: "?"
  }
  Column(
    Modifier
      .fillMaxSize()
      .background(Cream)
      .verticalScroll(rememberScrollState()),
  ) {
    Row(
      Modifier
        .fillMaxWidth()
        .clip(RoundedCornerShape(bottomStart = 28.dp, bottomEnd = 28.dp))
        .background(Forest)
        .statusBarsPadding()
        .padding(horizontal = 8.dp, vertical = 12.dp),
      verticalAlignment = Alignment.CenterVertically,
    ) {
      Box(
        Modifier
          .clip(CircleShape)
          .clickable(onClick = onBack)
          .padding(10.dp),
      ) { Ic(R.drawable.ic_back, 24.dp) }
      Text("Ajustes e información", color = Color.White, fontSize = 20.sp, fontWeight = FontWeight.Bold)
    }

    Column(
      Modifier
        .padding(16.dp)
        .navigationBarsPadding(),
      verticalArrangement = Arrangement.spacedBy(16.dp),
    ) {
      Section("Ajustes") {
        Toggle(R.drawable.ic_hat, "Consejos para la foto", "Mostrar la guía en la pantalla de inicio.", prefs.showTips)
        Toggle(R.drawable.ic_magnifier, "Otras posibilidades", "Ver los tres diagnósticos más probables.", prefs.showAlternatives)
        Toggle(R.drawable.ic_bolt, "Tiempo de análisis", "Mostrar cuánto tardó el modelo en el teléfono.", prefs.showTiming)
      }
      Section("Información") {
        InfoRow(R.drawable.ic_offline, "Funciona sin internet", "Todo el análisis se hace sin conexión, ideal en el campo.")
        InfoRow(R.drawable.ic_lock, "Privado", "Las fotos no salen del dispositivo.")
        InfoRow(R.drawable.ic_leaf, "38 diagnósticos", "26 enfermedades y 12 hojas sanas en 14 cultivos (PlantVillage).")
        InfoRow(R.drawable.ic_chip, "Modelo", "MobileNetV3-Large (E1, INT8, 4,3 MB) ejecutado con ExecuTorch en el teléfono. F1 de 0,992 en 8.148 hojas de prueba.")
        InfoRow(R.drawable.ic_school, "Proyecto académico", "Procesamiento Digital de Imágenes, UNAL Manizales, Grupo 4.")
        InfoRow(R.drawable.ic_info, "Versión", version)
      }
    }
  }
}

@Composable
private fun Section(title: String, content: @Composable () -> Unit) {
  Column(
    Modifier
      .fillMaxWidth()
      .background(Paper, RoundedCornerShape(20.dp))
      .border(1.dp, Sprout.copy(alpha = 0.5f), RoundedCornerShape(20.dp))
      .padding(16.dp),
    verticalArrangement = Arrangement.spacedBy(14.dp),
  ) {
    Text(title, fontWeight = FontWeight.SemiBold, color = Forest, fontSize = 17.sp)
    content()
  }
}

@Composable
private fun Toggle(@DrawableRes icon: Int, title: String, body: String, flag: Prefs.Flag) {
  Row(
    Modifier
      .fillMaxWidth()
      .clickable { flag.set(!flag.value) },
    verticalAlignment = Alignment.CenterVertically,
    horizontalArrangement = Arrangement.spacedBy(12.dp),
  ) {
    Ic(icon, 28.dp)
    Column(Modifier.weight(1f)) {
      Text(title, fontWeight = FontWeight.Medium, color = Ink, fontSize = 15.sp)
      Text(body, color = Ink.copy(alpha = 0.65f), fontSize = 13.sp)
    }
    Switch(
      checked = flag.value,
      onCheckedChange = flag::set,
      colors = SwitchDefaults.colors(checkedTrackColor = Leaf, checkedThumbColor = Paper),
    )
  }
}

@Composable
private fun InfoRow(@DrawableRes icon: Int, title: String, body: String) {
  Row(horizontalArrangement = Arrangement.spacedBy(12.dp), verticalAlignment = Alignment.CenterVertically) {
    Ic(icon, 28.dp)
    Column {
      Text(title, fontWeight = FontWeight.Medium, color = Ink, fontSize = 15.sp)
      Text(body, color = Ink.copy(alpha = 0.65f), fontSize = 13.sp)
    }
  }
}

private fun DrawScope.drawLeaf(center: Offset, length: Float, degrees: Float, color: Color) {
  rotate(degrees, center) {
    val half = length / 2
    val path = Path().apply {
      moveTo(center.x, center.y - half)
      cubicTo(center.x + half * 0.9f, center.y - half * 0.4f, center.x + half * 0.7f, center.y + half * 0.6f, center.x, center.y + half)
      cubicTo(center.x - half * 0.7f, center.y + half * 0.6f, center.x - half * 0.9f, center.y - half * 0.4f, center.x, center.y - half)
      close()
    }
    drawPath(path, color)
    drawLine(Forest.copy(alpha = 0.5f), Offset(center.x, center.y - half * 0.8f), Offset(center.x, center.y + half * 1.2f), 2.dp.toPx())
  }
}

private fun DrawScope.drawSprout(base: Offset, h: Float) {
  drawLine(Leaf, base, Offset(base.x, base.y - h), 1.6.dp.toPx(), StrokeCap.Round)
  val left = Path().apply {
    moveTo(base.x, base.y - h * 0.55f)
    quadraticTo(base.x - h * 0.9f, base.y - h * 0.9f, base.x - h * 0.8f, base.y - h * 1.2f)
    quadraticTo(base.x - h * 0.2f, base.y - h * 1.1f, base.x, base.y - h * 0.55f)
  }
  val right = Path().apply {
    moveTo(base.x, base.y - h * 0.8f)
    quadraticTo(base.x + h * 0.9f, base.y - h * 1.1f, base.x + h * 0.8f, base.y - h * 1.45f)
    quadraticTo(base.x + h * 0.2f, base.y - h * 1.35f, base.x, base.y - h * 0.8f)
  }
  drawPath(left, Sprout)
  drawPath(right, Leaf)
}

private const val LOW_CONFIDENCE = 0.6f
