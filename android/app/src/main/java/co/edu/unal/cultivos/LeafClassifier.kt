package co.edu.unal.cultivos

import android.content.Context
import android.graphics.Bitmap
import org.json.JSONObject
import org.pytorch.executorch.EValue
import org.pytorch.executorch.Module
import org.pytorch.executorch.Tensor
import java.io.File
import kotlin.math.exp
import kotlin.math.roundToInt

data class LeafClass(
  val id: String,
  val name: String,
  val crop: String,
  val healthy: Boolean,
  val agent: String?,
  val advice: String,
)

data class Prediction(val leafClass: LeafClass, val probability: Float)

data class Diagnosis(val top: List<Prediction>, val inferenceMs: Long)

class LeafClassifier(context: Context) {
  val classes: List<LeafClass>
  val disclaimer: String
  private val module: Module

  init {
    val json = JSONObject(context.assets.open(LABELS_ASSET).bufferedReader().use { it.readText() })
    disclaimer = json.getString("aviso")
    val array = json.getJSONArray("classes")
    classes = (0 until array.length())
      .map { array.getJSONObject(it) }
      .sortedBy { it.getInt("index") }
      .map {
        LeafClass(
          id = it.getString("id"),
          name = it.getString("nombre"),
          crop = it.getString("cultivo"),
          healthy = it.getBoolean("sana"),
          agent = if (it.isNull("agente")) null else it.getString("agente"),
          advice = it.getString("recomendacion"),
        )
      }
    module = Module.load(assetToFile(context, MODEL_ASSET).absolutePath)
  }

  fun classify(bitmap: Bitmap, k: Int = 3): Diagnosis {
    val input = Tensor.fromBlob(toChwFloats(bitmap), longArrayOf(1, 3, INPUT_SIZE.toLong(), INPUT_SIZE.toLong()))
    val start = System.nanoTime()
    val logits = module.forward(EValue.from(input))[0].toTensor().dataAsFloatArray
    val elapsed = (System.nanoTime() - start) / 1_000_000
    val probs = softmax(logits)
    val top = probs.indices.sortedByDescending { probs[it] }.take(k).map { Prediction(classes[it], probs[it]) }
    return Diagnosis(top, elapsed)
  }

  /** Same as src/data.py eval_transform: resize short side to 256, center crop 224, RGB in [0, 1]. */
  private fun toChwFloats(source: Bitmap): FloatArray {
    val scale = RESIZE_SIZE.toFloat() / minOf(source.width, source.height)
    val w = maxOf(RESIZE_SIZE, (source.width * scale).toInt())
    val h = maxOf(RESIZE_SIZE, (source.height * scale).toInt())
    // Bilinear scaling skips pixels when shrinking more than 2x; halving first averages them like PIL's antialiased resize.
    var halved = source
    while (minOf(halved.width, halved.height) / 2 >= RESIZE_SIZE) {
      halved = Bitmap.createScaledBitmap(halved, halved.width / 2, halved.height / 2, true)
    }
    val resized = Bitmap.createScaledBitmap(halved, w, h, true)
    val left = ((w - INPUT_SIZE) / 2f).roundToInt()
    val top = ((h - INPUT_SIZE) / 2f).roundToInt()
    val pixels = IntArray(INPUT_SIZE * INPUT_SIZE)
    resized.getPixels(pixels, 0, INPUT_SIZE, left, top, INPUT_SIZE, INPUT_SIZE)
    val plane = INPUT_SIZE * INPUT_SIZE
    val out = FloatArray(3 * plane)
    for (i in pixels.indices) {
      val p = pixels[i]
      out[i] = ((p shr 16) and 0xFF) / 255f
      out[plane + i] = ((p shr 8) and 0xFF) / 255f
      out[2 * plane + i] = (p and 0xFF) / 255f
    }
    return out
  }

  private fun softmax(logits: FloatArray): FloatArray {
    val max = logits.max()
    val exps = logits.map { exp((it - max).toDouble()) }
    val sum = exps.sum()
    return FloatArray(logits.size) { (exps[it] / sum).toFloat() }
  }

  companion object {
    const val MODEL_ASSET = "model.pte"
    const val LABELS_ASSET = "classes.json"
    const val INPUT_SIZE = 224
    const val RESIZE_SIZE = 256

    /** ExecuTorch needs a real file path, so the bundled model is copied to internal storage after each install or update. */
    private fun assetToFile(context: Context, name: String): File {
      val file = File(context.filesDir, name)
      val installed = context.packageManager.getPackageInfo(context.packageName, 0).lastUpdateTime
      val assetSize = context.assets.openFd(name).use { it.length }
      if (!file.exists() || file.length() != assetSize || file.lastModified() < installed) {
        context.assets.open(name).use { input -> file.outputStream().use { input.copyTo(it) } }
      }
      return file
    }
  }
}
