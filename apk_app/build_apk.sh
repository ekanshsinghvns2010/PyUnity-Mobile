#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

APP_DIR="$HOME/MyEngine/apk_app"
ANDROID_JAR="$APP_DIR/libs/android.jar"
BUILD_DIR="$APP_DIR/build"

if [ ! -f "$ANDROID_JAR" ]; then
  echo "Missing $ANDROID_JAR"
  echo "Place a valid Android platform android.jar at: $ANDROID_JAR"
  exit 1
fi

rm -rf "$BUILD_DIR"
mkdir -p "$BUILD_DIR/res_flat" "$BUILD_DIR/gen" "$BUILD_DIR/classes" "$BUILD_DIR/dex"

aapt2 compile --dir "$APP_DIR/res" -o "$BUILD_DIR/res_flat"
aapt2 link \
  --proto-format -o "$BUILD_DIR/base.apk" \
  --java "$BUILD_DIR/gen" \
  -I "$ANDROID_JAR" \
  --manifest "$APP_DIR/AndroidManifest.xml" \
  "$BUILD_DIR/res_flat/"*.flat

javac -source 17 -target 17 -cp "$ANDROID_JAR" -d "$BUILD_DIR/classes" \
  "$BUILD_DIR/gen/com/myengine/app/R.java" \
  $(find "$APP_DIR/src" -name "*.java")

if command -v d8 >/dev/null 2>&1; then
  d8 --lib "$ANDROID_JAR" --output "$BUILD_DIR/dex" $(find "$BUILD_DIR/classes" -name "*.class")
elif command -v dx >/dev/null 2>&1; then
  dx --dex --output="$BUILD_DIR/dex/classes.dex" "$BUILD_DIR/classes"
else
  echo "Missing d8 or dx in PATH."
  exit 1
fi

cp "$BUILD_DIR/base.apk" "$BUILD_DIR/unsigned.apk"
(cd "$BUILD_DIR/dex" && zip -q "$BUILD_DIR/unsigned.apk" classes.dex)

KS="$BUILD_DIR/debug.keystore"
keytool -genkeypair -v -keystore "$KS" -storepass android -keypass android \
  -alias androiddebugkey -keyalg RSA -keysize 2048 -validity 10000 \
  -dname "CN=MyEngine,O=Dev,C=US" >/dev/null 2>&1

apksigner sign --ks "$KS" --ks-pass pass:android --key-pass pass:android \
  --out "$BUILD_DIR/MyEngineApp.apk" "$BUILD_DIR/unsigned.apk"

mkdir -p /sdcard/Download
cp "$BUILD_DIR/MyEngineApp.apk" /sdcard/Download/MyEngineApp.apk
echo "SUCCESS -> /sdcard/Download/MyEngineApp.apk"
