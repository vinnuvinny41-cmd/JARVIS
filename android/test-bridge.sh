#!/usr/bin/env bash
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
jar="${JARVIS_JSON_JAR:-}"
[[ -f "$jar" ]] || { echo "Set JARVIS_JSON_JAR to an org.json JAR for this JVM-only test." >&2; exit 2; }
out="$(mktemp -d)"
trap 'rm -rf -- "$out"' EXIT
javac --release 11 -encoding UTF-8 -cp "$jar" -d "$out" \
    "$here/src/org/jarvis/companion/BridgePolicy.java" \
    "$here/src/org/jarvis/companion/BridgeClient.java" \
    "$here/tests/org/jarvis/companion/BridgeClientTest.java"
python -B "$here/tests/run_bridge_fixture.py" "$out:$jar"
