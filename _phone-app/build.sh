#!/usr/bin/env bash
# Builds and signs the NMX Creator app (APK) with Google's own Android tools, which are already on GitHub's machines. No downloads.
# Started by scripts/build_phone.py, which runs inside "Publish scheduled posts" when anything in the app has changed.
# Needs PUSH_API_KEY (the secret reader notifications already use), only to lock and unlock the app's signing key.
set -euo pipefail
cd "$(dirname "$0")"
SDK="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-/usr/local/lib/android/sdk}}"; [ -d "$SDK/build-tools" ] || { echo "REASON: no Android tools on this machine"; exit 1; }
BT="$(ls -d "$SDK"/build-tools/*/ | grep -E '/[0-9.]+/$' | sort -V | tail -1)"; JAR="$SDK/platforms/android-34/android.jar"
[ -f "$JAR" ] || JAR="$(ls "$SDK"/platforms/android-*/android.jar | sort -V | tail -1)"
[ -n "${PUSH_API_KEY:-}" ] || { echo "REASON: the PUSH_API_KEY secret is missing (the one reader notifications use)"; exit 1; }
command -v javac >/dev/null || { [ -n "${JAVA_HOME_17_X64:-}" ] && export JAVA_HOME="$JAVA_HOME_17_X64" PATH="$JAVA_HOME_17_X64/bin:$PATH"; }
echo "Using $BT, $JAR and $(javac -version 2>&1)"
CODE="$(( ($(date +%s) - 1767225600) / 60 ))"; NAME="$(TZ=Asia/Kolkata date +%Y.%m.%d.%H%M)"        # minutes since 1 January 2026, so a newer build always installs over an older one
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT; OUT="../dashboard/creator/phone/nmx-creator.apk"
mkdir -p "$W/assets" "$W/gen" "$W/classes" "$W/dex"
cp ../dashboard/creator/phone/index.html "$W/assets/index.html"
"$BT/aapt2" compile --dir res -o "$W/res.zip"
"$BT/aapt2" link -o "$W/base.apk" -I "$JAR" --manifest AndroidManifest.xml --java "$W/gen" -A "$W/assets" --min-sdk-version 26 --target-sdk-version 34 --version-code "$CODE" --version-name "$NAME" "$W/res.zip"
javac -source 8 -target 8 -Xlint:-options -encoding UTF-8 -classpath "$JAR" -d "$W/classes" $(find src "$W/gen" -name '*.java')
"$BT/d8" --release --min-api 26 --lib "$JAR" --output "$W/dex" $(find "$W/classes" -name '*.class')
(cd "$W/dex" && zip -q -X "$W/base.apk" classes.dex)
"$BT/zipalign" -f -p 4 "$W/base.apk" "$W/aligned.apk"
# The signing key: made once, kept in the repository as an encrypted file, locked with a password only your secret can make.
PASS="$(printf 'nmx-creator-app' | openssl dgst -sha256 -hmac "$PUSH_API_KEY" -r | cut -c1-64)"; export PASS
if [ -f signing.p12 ] && keytool -list -keystore signing.p12 -storetype PKCS12 -storepass:env PASS >/dev/null 2>&1; then echo "Signing with the saved key"; else
  [ -f signing.p12 ] && echo "NOTE: the saved signing key doesn't open with today's PUSH_API_KEY, so a new one was made. Uninstall the old app before installing this one."
  rm -f signing.p12; keytool -genkeypair -keystore signing.p12 -storetype PKCS12 -storepass:env PASS -alias app -keyalg RSA -keysize 3072 -sigalg SHA256withRSA -validity 10950 -dname "CN=NMX Labs"
fi
"$BT/apksigner" sign --ks signing.p12 --ks-type PKCS12 --ks-key-alias app --ks-pass env:PASS --out "$W/app.apk" "$W/aligned.apk"
"$BT/apksigner" verify --min-sdk-version 26 "$W/app.apk"
"$BT/aapt2" dump badging "$W/app.apk" > "$W/badge.txt" || true; head -1 "$W/badge.txt" || true
mv "$W/app.apk" "$OUT"
echo "VERSION: $NAME"
