#!/usr/bin/env bash
set -e

PLATFORM_JAR="${ANDROID_HOME:-$ANDROID_SDK_ROOT}/platforms/android-34/android.jar"

rm -rf build
mkdir -p build/gen build/obj build/apk

aapt2 compile --dir res -o build/res.zip
aapt2 link \
  --proto-format \
  -o build/apk/unaligned.apk \
  -I "$PLATFORM_JAR" \
  --manifest AndroidManifest.xml \
  --java build/gen \
  -R build/res.zip \
  --auto-add-overlay

find src build/gen -name "*.java" > build/sources.txt
javac -d build/obj -cp "$PLATFORM_JAR" @build/sources.txt

d8 --dex --output build/apk build/obj

cp -r build/apk/classes.dex build/apk_classes.zip
(cd build/apk && zip -q -r ../unsigned.apk .)

zipalign -f -p 4 build/unsigned.apk build/aligned.apk

if [ ! -f debug.keystore ]; then
  keytool -genkeypair \
    -keystore debug.keystore \
    -storepass android \
    -keypass android \
    -alias androiddebugkey \
    -keyalg RSA \
    -keysize 2048 \
    -validity 10000 \
    -dname "CN=Android Debug,O=Android,C=US"
fi

apksigner sign \
  --ks debug.keystore \
  --ks-pass pass:android \
  --key-pass pass:android \
  --out build/MyEngineApp.apk \
  build/aligned.apk

echo "Built APK: apk_app/build/MyEngineApp.apk"
