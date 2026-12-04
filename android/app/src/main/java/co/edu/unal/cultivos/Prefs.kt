package co.edu.unal.cultivos

import android.content.Context
import androidx.compose.runtime.MutableState
import androidx.compose.runtime.mutableStateOf

class Prefs(context: Context) {
  private val store = context.getSharedPreferences("settings", Context.MODE_PRIVATE)

  val showTips = flag("show_tips")
  val showAlternatives = flag("show_alternatives")
  val showTiming = flag("show_timing")

  private fun flag(key: String): Flag = Flag(key, mutableStateOf(store.getBoolean(key, true)))

  inner class Flag(private val key: String, private val state: MutableState<Boolean>) {
    val value: Boolean get() = state.value

    fun set(value: Boolean) {
      state.value = value
      store.edit().putBoolean(key, value).apply()
    }
  }
}
