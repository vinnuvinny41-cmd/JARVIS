# JARVIS — Personal AI Assistant

![Platform](https://img.shields.io/badge/Platform-Windows-blue)
![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Early%20Beta-orange)

JARVIS is an open-source, multilingual AI-powered personal assistant designed for Windows. It combines local AI inference, voice interaction, web search, conversation memory, and desktop automation.

The project aims to make personal AI assistants more accessible, customizable, and privacy-conscious.

## Features

- Local AI inference powered by Ollama
- Multilingual support: English, Hindi, Hinglish, and Telugu
- Voice recognition using Faster Whisper
- Online and offline text-to-speech options
- Intelligent web search integration
- Desktop graphical user interface
- Optional conversation memory
- Microphone selection and audio diagnostics
- Hardware and AI performance benchmarking
- Experimental remote text chat
- Automated regression test suite

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Local AI | Ollama |
| Speech Recognition | Faster Whisper |
| Online Speech | Edge TTS |
| Offline Speech | Windows SAPI5 |
| Web Search | DDGS |
| Audio Processing | NumPy and SciPy |
| Platform | Windows |

## Installation

### Requirements

- Windows 10 or Windows 11
- Python 3.11 or 3.12
- Ollama installed and running
- A configured Ollama model named `jarvis`
- Microphone for voice interaction

### Windows installer

For a candidate build, open the matching commit's **Windows installer** run in
[GitHub Actions](https://github.com/vinnuvinny41-cmd/JARVIS/actions/workflows/windows-installer.yml)
and extract the `JARVIS-Windows-Installer` artifact. Compare the result of
`Get-FileHash .\JARVIS_Setup.exe -Algorithm SHA256` with `SHA256SUMS.txt`
before running the unsigned installer. The checksum verifies the file against
the build output.

Install 64-bit Python 3.11 or 3.12 with Tkinter and start Ollama before
selecting **Configure and launch JARVIS** in Setup. Run `ollama list` first.
If there is no `jarvis` model, run `ollama pull qwen2.5:3b`, then
`ollama cp qwen2.5:3b jarvis`. Keep an existing `jarvis` model. Setup
installs JARVIS for the current user. First-run dependency setup requires
internet access. The Start menu also offers **Configure JARVIS** to retry setup.

Uninstall JARVIS through Windows Settings. Conversation history, if enabled,
is stored at `%USERPROFILE%\.jarvis\history.json`. Use **Clear conversation
memory** in the app to remove it. Ollama models are managed separately.

### Run from source

1. Download or clone this repository.
2. Install Python and Ollama.
3. Open PowerShell and run `ollama list`. If you already have a model named `jarvis`, continue. For a fresh install, run `ollama pull qwen2.5:3b`, then `ollama cp qwen2.5:3b jarvis`.
4. Run `setup_windows.bat`.
5. Run `start_windows.bat`.

The setup script creates an isolated Python virtual environment and installs the required dependencies.

## Diagnostics

From the installed app folder or repository, use PowerShell:

```powershell
.\.venv\Scripts\python.exe jarvis_doctor.py
.\.venv\Scripts\python.exe -X utf8 jarvis_benchmark.py --repeat 2
.\.venv\Scripts\python.exe jarvis_hardware.py
.\.venv\Scripts\python.exe -X utf8 jarvis_mic_check.py --list
```

Run the hardware report immediately after the benchmark. Check `ollama ps`
for the model's CPU/GPU split and compare cold and warm request times. GPU
residency measures Ollama inference. Whisper speech recognition uses CPU.

Choose the physical microphone's index from `--list`, then run the following
commands, substituting that index for `1`. Read the reference aloud when
prompted. Repeat with known Hindi, Hinglish, and Telugu phrases to check the
languages you use. The first voice check may download the Whisper model.

```powershell
.\.venv\Scripts\python.exe -X utf8 jarvis_mic_check.py --device 1 --seconds 6
.\.venv\Scripts\python.exe -X utf8 jarvis_voice_check.py --device 1 --expected English --reference "Please open the calculator"
```

The signal check keeps audio in memory and reports peak, loudness, and
clipping. If capture fails, verify Windows microphone access for desktop apps
and test another listed input. In the desktop app, confirm the recorded text
appears as a draft before sending and verify playback with the intended output.

## Testing

Run the regression test suite from the configured Python environment:

```bash
python -m unittest discover -v
```

### Release verification

Check the Windows Python 3.11 and 3.12 jobs and the installer workflow for
the same commit. The installer workflow silently installs, reinstalls, and
uninstalls the application before uploading the EXE and SHA-256 checksum.
Version tags such as `v0.2.0-rc.1` set the installer version. Before
publishing a stable GitHub Release, verify interactive first launch on
Windows, physical microphone capture, speech transcription, playback, and
Ollama GPU residency. Attach the tested EXE and its checksum to the release.

### Optional wake phrase

Choose your microphone and click **Listen for “Jarvis”**. Say “Jarvis” and your
request in the same phrase, for example, “Jarvis, what time is it?” This mode
records up to four six-second chunks and transcribes them locally with Whisper.
Model loading and transcription can take additional time. The first run may
download the Whisper model. Click **Stop listening** to discard the current
result and prevent another recording. A match fills the draft only; it never
sends the request or runs an action on its own. Listening is off on launch and
does not run in the background. Short phrases can be missed at chunk boundaries;
use the regular Record voice button if that happens.

## Privacy and Security

- Local AI inference through Ollama.
- Optional conversation memory stored locally.
- Online speech and web search require external services.
- PC actions are off by default. In the desktop app, select **Request PC actions
  for this message**, send, and confirm the exact draft. Recorded speech remains
  a draft until reviewed. Canceling keeps the draft and sends nothing.
- In the interactive terminal, prefix a single command with `/pc ` (for example,
  `/pc open calculator`). Piped input and remote chat cannot authorize PC actions.
- Remote chat is restricted to loopback by default.
- Do not expose the remote service directly to the internet.
- Never commit API keys, passwords, or personal credentials.

## Development Roadmap

- [x] Local AI integration
- [x] Desktop interface
- [x] Multilingual voice recognition
- [x] Web search integration
- [x] Optional conversation memory
- [x] Hardware diagnostics
- [ ] Improved voice recognition accuracy
- [ ] Advanced desktop automation
- [ ] Native Android application
- [ ] Secure cross-device synchronization
- [ ] Validate opt-in wake phrase on Windows microphones
- [x] Automated Windows tests on Python 3.11 and 3.12
- [ ] Stable public release

## Android companion preview

The [native Android USB companion](android/README.md) can send text to the
existing PC bridge without granting PC action permissions. It is a test
build, not wireless or shared-history sync.

## Contributing

Contributions, bug reports, and feature suggestions are welcome.

Please open a GitHub issue to report bugs or propose improvements.

## Project Status

JARVIS is currently in early beta development. Live Windows, microphone, model performance, and cross-device functionality require further validation.

## License

This project is licensed under the MIT License.

## Developer

Developed and maintained by [vinnuvinny41-cmd](https://github.com/vinnuvinny41-cmd).

---

**JARVIS — Building a smarter, more accessible personal AI assistant.**

### Optional local Vosk speech recognition

The default recognizer is unchanged. To explicitly use a local Vosk model in
place of Faster Whisper, install the optional `vosk` package in the JARVIS
environment and set both variables in the terminal that launches the desktop:

```powershell
$env:JARVIS_VOSK_MODEL = 'C:\path\to\extracted-vosk-model'
$env:JARVIS_VOSK_LANGUAGE = 'hi'
```

Use an extracted model you trust from the official [Vosk model list](https://alphacephei.com/vosk/models).
The language must match the model (`hi`, `en`, or `te`). In the app, set the
microphone language to Auto or the matching language. Auto uses that model's
language; it does not detect or switch languages. Vosk does not download any
model here, and the existing record/review flow still applies. To return to
Faster Whisper, clear these variables for the launch terminal. No change to
Windows application security settings is needed.
