#!/usr/bin/env bash
set -e

SDK_ROOT="${ANDROID_HOME:-$ANDROID_SDK_ROOT}"
PLATFORM_JAR="$SDK_ROOT/platforms/android-34/android.jar"
AAPT2_BIN="$(find "$SDK_ROOT/build-tools" -name aapt2 -type f 2>/dev/null | sort -V | tail -n 1)"

if [ -z "$AAPT2_BIN" ]; then
  echo "aapt2 not found in $SDK_ROOT/build-tools. Contents:" >&2
  ls -la "$SDK_ROOT" "$SDK_ROOT/build-tools" 2>&1 >&2 || true
  exit 1
fi

BUILD_TOOLS_DIR="$(dirname "$AAPT2_BIN")"
export PATH="$BUILD_TOOLS_DIR:$PATH"

rm -rf build
mkdir -p build/gen build/obj build/apk_staging

aapt2 compile --dir res -o build/res.zip
aapt2 link \
  -o build/linked.apk \
  -I "$PLATFORM_JAR" \
  --manifest AndroidManifest.xml \
  --java build/gen \
  -R build/res.zip \
  --auto-add-overlay

unzip -q build/linked.apk -d build/apk_staging

find src build/gen -name "*.java" > build/sources.txt
javac -d build/obj -cp "$PLATFORM_JAR" @build/sources.txt

CLASS_FILES="$(find build/obj -name "*.class")"
if [ -z "$CLASS_FILES" ]; then
  echo "No .class files compiled into build/obj" >&2
  exit 1
fi

d8 --lib "$PLATFORM_JAR" --output build/apk_staging $CLASS_FILES

(cd build/apk_staging && zip -q -r ../unsigned.apk .)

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
