#!/usr/bin/env bash
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
sdk="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-}}"
if [[ -z "$sdk" ]]; then echo "Set ANDROID_HOME to an installed SDK." >&2; exit 2; fi
bt="$sdk/build-tools/35.0.0"
api="$sdk/platforms/android-35/android.jar"
[[ -f "$api" ]] || { echo "Missing Android SDK Platform 35." >&2; exit 2; }
for tool in aapt2 d8 zipalign apksigner; do
    [[ -x "$bt/$tool" ]] || { echo "Missing SDK Build Tools 35.0.0: $tool." >&2; exit 2; }
done
out="$here/build"
mkdir -p -- "$out"
scratch="$(mktemp -d "$out/work.XXXXXX")"
trap 'rm -rf -- "$scratch"' EXIT
mkdir -p -- "$scratch/classes" "$scratch/dex"
"$bt/aapt2" compile --dir "$here/res" -o "$scratch/resources.zip"
"$bt/aapt2" link -I "$api" --manifest "$here/AndroidManifest.xml" \
    -o "$scratch/unaligned.apk" "$scratch/resources.zip"
mapfile -d '' sources < <(find "$here/src" -name '*.java' -print0)
javac --release 11 -encoding UTF-8 -classpath "$api" -d "$scratch/classes" "${sources[@]}"
mapfile -d '' classes < <(find "$scratch/classes" -name '*.class' -print0)
"$bt/d8" --min-api 26 --lib "$api" --output "$scratch/dex" "${classes[@]}"
zip -q -j "$scratch/unaligned.apk" "$scratch/dex/classes.dex"
"$bt/zipalign" -f -p 4 "$scratch/unaligned.apk" "$scratch/aligned.apk"
keystore="${JARVIS_ANDROID_DEBUG_KEYSTORE:-${XDG_DATA_HOME:-$HOME/.local/share}/jarvis-android/debug.keystore}"
if [[ ! -f "$keystore" ]]; then
    ( umask 077
      mkdir -p -- "$(dirname -- "$keystore")"
      keytool -genkeypair -keystore "$keystore" -storepass android -keypass android \
        -alias androiddebugkey -dname 'CN=Android Debug,O=Android,C=US' \
        -keyalg RSA -keysize 2048 -validity 3650 >/dev/null
    )
fi
name=JARVIS-Companion-debug.apk
"$bt/apksigner" sign --ks "$keystore" --ks-key-alias androiddebugkey \
    --ks-pass pass:android --key-pass pass:android \
    --out "$scratch/$name" "$scratch/aligned.apk"
"$bt/apksigner" verify --verbose "$scratch/$name"
"$bt/aapt2" dump badging "$scratch/$name" | sed -n '1,10p'
mv -- "$scratch/$name" "$out/$name"
(cd -- "$out"; sha256sum "$name" > "$name.sha256")
printf 'Debug APK: %s\n' "$out/$name"
