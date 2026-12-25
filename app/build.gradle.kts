plugins {
    id("com.android.application")
}

val minefadeVersionName = "1.1.12"
val minefadeAbis = listOf("arm64-v8a", "armeabi-v7a", "x86_64")

android {
    namespace = "com.minefade.nativeengine"
    compileSdk = 36
    ndkVersion = "28.2.13676358"

    defaultConfig {
        applicationId = "com.minefade.nativeengine"
        minSdk = 24
        targetSdk = 36
        versionCode = 61
        versionName = minefadeVersionName

        ndk {
            abiFilters += minefadeAbis
        }

        externalNativeBuild {
            cmake {
                cppFlags += listOf("-std=c++20", "-Wall", "-Wextra", "-Wpedantic")
                arguments += listOf(
                    "-DANDROID_STL=c++_shared",
                    "-DMINEFADE_ENGINE_VERSION=${minefadeVersionName}",
                    "-DANDROID_SUPPORT_FLEXIBLE_PAGE_SIZES=ON",
                )
            }
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    externalNativeBuild {
        cmake {
            path = file("src/main/cpp/CMakeLists.txt")
            version = "3.22.1"
        }
    }

    signingConfigs {
        create("release") {
            val keyStorePath = System.getenv("MINEFADE_RELEASE_KEYSTORE_PATH")
            if (!keyStorePath.isNullOrBlank()) {
                storeFile = file(keyStorePath)
                storeType = "JKS"
                storePassword = System.getenv("MINEFADE_RELEASE_STORE_PASSWORD")
                keyAlias = System.getenv("MINEFADE_RELEASE_KEY_ALIAS")
                keyPassword = System.getenv("MINEFADE_RELEASE_KEY_PASSWORD")
            }
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            isDebuggable = false
            signingConfig = signingConfigs.getByName("release")
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
            ndk { debugSymbolLevel = "FULL" }
        }
    }

    androidResources {
        // SoundPool opens these PCM assets through AssetFileDescriptor, which needs uncompressed assets.
        noCompress += listOf("wav")
    }

    packaging {
        jniLibs {
            useLegacyPackaging = false
        }
        resources {
            excludes += setOf("META-INF/DEPENDENCIES", "META-INF/NOTICE", "META-INF/LICENSE")
        }
    }
}

// Only the persistent, non-debuggable Release variant is distributable.
// CI uses this same signed APK on ARM devices and the x86_64 Android emulator.
androidComponents {
    // The VariantBuilder is an explicit lambda parameter in AGP 9.5.
    beforeVariants(selector().withBuildType("debug")) { variantBuilder ->
        variantBuilder.enable = false
    }
}
