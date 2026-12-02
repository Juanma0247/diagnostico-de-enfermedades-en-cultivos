package co.edu.unal.cultivos

import android.app.Application
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Matrix
import android.net.Uri
import androidx.exifinterface.media.ExifInterface
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

data class UiState(
  val loadingModel: Boolean = true,
  val busy: Boolean = false,
  val photo: Bitmap? = null,
  val diagnosis: Diagnosis? = null,
  val disclaimer: String = "",
  val error: String? = null,
)

class DiagnosisViewModel(app: Application) : AndroidViewModel(app) {
  private val _state = MutableStateFlow(UiState())
  val state: StateFlow<UiState> = _state
  private var classifier: LeafClassifier? = null

  init {
    viewModelScope.launch {
      runCatching { withContext(Dispatchers.Default) { LeafClassifier(app) } }
        .onSuccess { c ->
          classifier = c
          _state.update { it.copy(loadingModel = false, disclaimer = c.disclaimer) }
        }
        .onFailure { e -> _state.update { it.copy(loadingModel = false, error = "No se pudo cargar el modelo: ${e.message}") } }
    }
  }

  fun analyze(uri: Uri) {
    val model = classifier ?: return
    _state.update { it.copy(busy = true, error = null, diagnosis = null) }
    viewModelScope.launch {
      runCatching {
        withContext(Dispatchers.Default) {
          val bitmap = decode(uri)
          bitmap to model.classify(bitmap)
        }
      }.onSuccess { (bitmap, diagnosis) ->
        _state.update { it.copy(busy = false, photo = bitmap, diagnosis = diagnosis) }
      }.onFailure { e ->
        _state.update { it.copy(busy = false, error = "No se pudo analizar la foto: ${e.message}") }
      }
    }
  }

  private fun decode(uri: Uri): Bitmap {
    val resolver = getApplication<Application>().contentResolver
    val bounds = BitmapFactory.Options().apply { inJustDecodeBounds = true }
    resolver.openInputStream(uri).use { BitmapFactory.decodeStream(it, null, bounds) }
    var sample = 1
    while (minOf(bounds.outWidth, bounds.outHeight) / (sample * 2) >= MAX_SHORT_SIDE) sample *= 2
    val bitmap = resolver.openInputStream(uri).use {
      BitmapFactory.decodeStream(it, null, BitmapFactory.Options().apply { inSampleSize = sample })
    } ?: error("formato de imagen no soportado")
    val rotation = resolver.openInputStream(uri).use { ExifInterface(it!!).rotationDegrees }
    if (rotation == 0) return bitmap
    val matrix = Matrix().apply { postRotate(rotation.toFloat()) }
    return Bitmap.createBitmap(bitmap, 0, 0, bitmap.width, bitmap.height, matrix, true)
  }

  companion object {
    private const val MAX_SHORT_SIDE = 512
  }
}
