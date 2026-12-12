#!/usr/bin/env bash
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
out="$(mktemp -d)"
trap 'rm -rf -- "$out"' EXIT
javac --release 11 -encoding UTF-8 -d "$out" \
    "$here/src/org/jarvis/companion/BridgePolicy.java" \
    "$here/tests/org/jarvis/companion/BridgePolicyTest.java"
java -cp "$out" org.jarvis.companion.BridgePolicyTest
