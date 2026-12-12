# JARVIS Companion (Android USB preview)

Native Android text chat for the existing PC engine. Android 8.0 or later.
This preview does not sync the desktop chat history, expose the PC over Wi-Fi,
or run PC commands. It uses the existing PC bridge's ephemeral session token
and accepts text only. The token stays in the Android activity's memory and
is not written to preferences, saved UI state, backups or app logs.

## Build a debug APK

Use Bash, a JDK (21 recommended), `zip`, Android SDK Platform 35, and Android
SDK Build Tools 35.0.0. Set `ANDROID_HOME` to your SDK, then run:

```bash
bash android/test.sh
bash android/build-debug.sh
```

The result and SHA-256 are placed in `android/build/`. The script uses a
local debug keystore, not a release key. Do not distribute it as a stable
production build or share the keystore.

## Test over your own USB cable

1. Start Ollama and confirm the `jarvis` model is available on your own PC.
2. In the existing desktop Python environment, run `python jarvis_remote.py`
   from the repository root. Reuse the session token it displays locally.
   Do not paste the token into chat, a bug report, or source code.
3. On your own test phone, enable USB debugging only for this test and approve
   your own PC. With [official Platform Tools](https://developer.android.com/tools/releases/platform-tools)
   connected to that phone, run `adb reverse tcp:8765 tcp:8765`, then install
   the debug APK with `adb install path/to/JARVIS-Companion-debug.apk`.
4. Open the app, enter the current token and send a harmless text message
   such as “What time is it?” Check the reply. No firewall rule, LAN exposure,
   account sign-up or API key is needed.
5. When done, stop the PC bridge, run `adb reverse --remove tcp:8765`, and
   turn USB debugging off if you don't normally use it.

The preview is for one trusted phone during testing. A separate reviewed
pairing mechanism and real handset verification are required before calling
this production PC–phone sync.

## Desktop bridge integration test

With a local org.json JAR (test dependency only), run
`JARVIS_JSON_JAR=/path/to/json.jar bash android/test-bridge.sh`. It binds
port 8765 temporarily to run an authenticated round trip against the PC
bridge with a fake engine, then shuts down. Stop any existing bridge first.
