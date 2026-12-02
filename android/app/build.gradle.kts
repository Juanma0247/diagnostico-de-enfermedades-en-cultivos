plugins {
  alias(libs.plugins.android.application)
  alias(libs.plugins.kotlin.compose)
}

android {
  namespace = "co.edu.unal.cultivos"
  compileSdk = 37

  defaultConfig {
    applicationId = "co.edu.unal.cultivos"
    minSdk = 26
    targetSdk = 36
    versionCode = 1
    versionName = "0.1.0-beta"
    ndk {
      abiFilters += listOf("arm64-v8a", "armeabi-v7a", "x86_64")
    }
  }

  buildTypes {
    release {
      isMinifyEnabled = true
      isShrinkResources = true
      proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
      signingConfig = signingConfigs.getByName("debug")
    }
  }

  compileOptions {
    sourceCompatibility = JavaVersion.VERSION_17
    targetCompatibility = JavaVersion.VERSION_17
  }

  buildFeatures {
    compose = true
  }

  androidResources {
    noCompress += "pte"
  }
}

val syncModel by tasks.registering(Copy::class) {
  description = "Copies labels/classes.json and models/release/android.pte into the app assets."
  from(rootProject.file("../labels/classes.json"))
  from(rootProject.file("../models/release")) {
    include("android.pte")
    rename { "model.pte" }
  }
  into(layout.projectDirectory.dir("src/main/assets"))
}

tasks.named("preBuild") { dependsOn(syncModel) }

dependencies {
  implementation(libs.androidx.core.ktx)
  implementation(libs.androidx.activity.compose)
  implementation(platform(libs.androidx.compose.bom))
  implementation(libs.androidx.compose.ui)
  implementation(libs.androidx.compose.ui.tooling.preview)
  implementation(libs.androidx.compose.material3)
  implementation(libs.androidx.lifecycle.runtime.compose)
  implementation(libs.androidx.lifecycle.viewmodel.compose)
  implementation(libs.androidx.exifinterface)
  implementation(libs.kotlinx.coroutines.android)
  implementation(libs.executorch.android)
  debugImplementation(libs.androidx.compose.ui.tooling)
}
