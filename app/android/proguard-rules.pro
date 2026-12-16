# kotlinx.serialization: keep the generated serializers of the library classes
-keepattributes *Annotation*, InnerClasses
-keepclassmembers class app.enhanceyt.data.** {
    *** Companion;
    kotlinx.serialization.KSerializer serializer(...);
}
-keep,includedescriptorclasses class app.enhanceyt.data.**$$serializer { *; }

# OkHttp / Okio
-dontwarn okhttp3.internal.platform.**
-dontwarn org.conscrypt.**
-dontwarn org.bouncycastle.**
-dontwarn org.openjsse.**

# V8 (thv8.cc) calls these back by name: call, callAsync, settled
-keep class app.enhanceyt.android.V8Runtime { *; }
