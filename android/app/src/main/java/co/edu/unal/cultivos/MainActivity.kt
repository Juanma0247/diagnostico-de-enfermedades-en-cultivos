package co.edu.unal.cultivos

import android.net.Uri
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.core.content.FileProvider
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import java.io.File

private val Green = Color(0xFF1B5E20)
private val LightGreen = Color(0xFFE8F5E9)

class MainActivity : ComponentActivity() {
  override fun onCreate(savedInstanceState: Bundle?) {
    super.onCreate(savedInstanceState)
    enableEdgeToEdge()
    setContent {
      MaterialTheme(colorScheme = lightColorScheme(primary = Green, secondaryContainer = LightGreen)) {
        DiagnosisScreen()
      }
    }
  }
}

@Composable
fun DiagnosisScreen(vm: DiagnosisViewModel = viewModel()) {
  val state by vm.state.collectAsStateWithLifecycle()
  val context = androidx.compose.ui.platform.LocalContext.current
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

  Scaffold { padding ->
    Column(
      modifier = Modifier
        .fillMaxSize()
        .padding(padding)
        .verticalScroll(rememberScrollState())
        .padding(16.dp),
      verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
      Text("Diagnóstico de cultivos", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold, color = Green)
      Text(
        "Toma una foto de una sola hoja, centrada y bien iluminada. Funciona sin internet.",
        style = MaterialTheme.typography.bodyMedium,
      )
      Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.fillMaxWidth()) {
        Button(
          onClick = { camera.launch(photoUri) },
          enabled = !state.loadingModel && !state.busy,
          modifier = Modifier.weight(1f),
        ) { Text("Tomar foto") }
        OutlinedButton(
          onClick = { gallery.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly)) },
          enabled = !state.loadingModel && !state.busy,
          modifier = Modifier.weight(1f),
        ) { Text("Galería") }
      }

      state.photo?.let {
        Image(
          bitmap = it.asImageBitmap(),
          contentDescription = "Foto analizada",
          contentScale = ContentScale.Crop,
          modifier = Modifier
            .fillMaxWidth()
            .aspectRatio(1f)
            .clip(RoundedCornerShape(12.dp)),
        )
      }
      if (state.loadingModel || state.busy) {
        Box(Modifier.fillMaxWidth(), contentAlignment = Alignment.Center) { CircularProgressIndicator() }
      }
      state.error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
      state.diagnosis?.let { DiagnosisCard(it, state.disclaimer) }
    }
  }
}

@Composable
private fun DiagnosisCard(diagnosis: Diagnosis, disclaimer: String) {
  val best = diagnosis.top.first()
  Card(colors = CardDefaults.cardColors(containerColor = LightGreen)) {
    Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
      Text(best.leafClass.name, style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
      Text("Confianza: ${"%.1f".format(best.probability * 100)} %")
      best.leafClass.agent?.let { Text("Causa: $it", style = MaterialTheme.typography.bodyMedium) }
      Text("Qué hacer: ${best.leafClass.advice}", style = MaterialTheme.typography.bodyMedium)
      if (best.probability < LOW_CONFIDENCE) {
        Text(
          "La confianza es baja. Toma otra foto de una sola hoja, de cerca y con buena luz.",
          color = MaterialTheme.colorScheme.error,
        )
      }
      Text("Otras posibilidades", fontWeight = FontWeight.SemiBold)
      diagnosis.top.forEach { p ->
        Text("${p.leafClass.name}: ${"%.1f".format(p.probability * 100)} %", style = MaterialTheme.typography.bodySmall)
        LinearProgressIndicator(progress = { p.probability }, modifier = Modifier.fillMaxWidth())
      }
      Text(
        "$disclaimer\nInferencia en el dispositivo: ${diagnosis.inferenceMs} ms",
        style = MaterialTheme.typography.bodySmall,
        color = Color.DarkGray,
      )
    }
  }
}

private const val LOW_CONFIDENCE = 0.6f
