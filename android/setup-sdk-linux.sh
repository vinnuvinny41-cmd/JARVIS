#!/usr/bin/env bash
# Obtain the same official Android SDK archives for local and CI builds.
set -euo pipefail
sdk="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-}}"
[[ -n "$sdk" ]] || { echo 'Set ANDROID_HOME to the SDK directory.' >&2; exit 2; }
mkdir -p -- "$sdk/platforms" "$sdk/build-tools"
tmp="$(mktemp -d)"
trap 'rm -rf -- "$tmp"' EXIT
cache="${JARVIS_ANDROID_SDK_CACHE:-$tmp}"
mkdir -p -- "$cache"
install_archive() {
    local archive="$1" digest="$2" subdir="$3" dest="$4" source="$5"
    [[ ! -d "$dest" ]] || return 0
    if [[ ! -f "$cache/$archive" ]]; then
        curl -fLsS --retry 2 --max-time 240 "https://dl.google.com/android/repository/$source" -o "$tmp/$archive.partial"
        printf '%s  %s\n' "$digest" "$tmp/$archive.partial" | sha1sum --check
        mv -- "$tmp/$archive.partial" "$cache/$archive"
    fi
    printf '%s  %s\n' "$digest" "$cache/$archive" | sha1sum --check
    mkdir -p -- "$tmp/$subdir"
    unzip -q "$cache/$archive" -d "$tmp/$subdir"
    case "$subdir" in
        build) test -x "$tmp/$subdir/android-15/aapt2"; mv -- "$tmp/$subdir/android-15" "$dest";;
        platform) test -f "$tmp/$subdir/android-35/android.jar"; mv -- "$tmp/$subdir/android-35" "$dest";;
    esac
}
install_archive build35.zip 2cfaa0bbb2336e9ec18ed3ecea84fa2e2af607bc build "$sdk/build-tools/35.0.0" build-tools_r35_linux.zip
install_archive api35.zip 0bb560a90a7a2cbd0dd8348224d518b638fe7949 platform "$sdk/platforms/android-35" platform-35_r02.zip
test -x "$sdk/build-tools/35.0.0/aapt2"
test -f "$sdk/platforms/android-35/android.jar"
