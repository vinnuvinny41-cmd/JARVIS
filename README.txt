Windows preview: use Python 3.11 or 3.12 in a virtual environment.
Install: python -m pip install -r requirements.txt
Optional PC controls: python -m pip install pyautogui
Start Ollama and ensure your existing jarvis model is installed (ollama list).
Run: python jarvis_desktop.py
Voice: click Record, speak for six seconds, review the transcript and press Send.
First voice use may download the Whisper small model; subsequent use can be offline.
CPU int8 recognition leaves GPU memory available for Ollama. Actual speed unmeasured.
Tests: python -m unittest discover -v
No live microphone, GUI, Ollama or Windows validation was performed here.
Memory: opt in using the checkbox at startup to restore up to 12 recent messages.
Stored as unencrypted JSON in ~/.jarvis/history.json. Unchecking stops saving but does not delete existing history. Clear conversation memory deletes the file and resets the engine context (not the visible chat log). Enable before chatting to restore prior context.
Speech output: optional checkbox, off by default. Sends reply text (up to 2000 characters) to the online Edge speech service; do not enable for private replies. Auto detects Hindi, Hinglish, Telugu and English; choose te manually for Roman Telugu. Offline mode is available separately; no automatic fallback. Text remains available on speech failure. Audio is temporary. Playback and network service not tested live.

Offline speech: select offline in the speech mode dropdown. Windows SAPI5
and an installed matching voice are required. Hindi/Telugu voices may not
be exposed to SAPI5 even when installed in Windows Settings. Roman Hinglish
selects Hindi automatically; manual selection is also available. No automatic
online fallback, to avoid sending text without consent. Offline speech
uses a separate worker with a 120-second timeout. Live Windows audio is not yet verified.

Windows setup helper: extract the entire ZIP, run setup_windows.bat, then
start_windows.bat. Requires Python launcher with Python 3.12 or 3.11 and
existing Ollama jarvis model. Creates an isolated .venv in the extracted folder;
does not change the existing model or install Ollama. The diagnostic checks
module discovery and local Ollama model listing, not live inference or audio.
The batch files have not been executed on Windows in this environment.

Optional local model benchmark: after starting Ollama, run
.venv\Scripts\python.exe -X utf8 jarvis_benchmark.py
It prints four language samples, wall-clock seconds, generation tokens/sec
(if reported by Ollama), and completion reason. First request may include
model loading; later requests can be warm. Inspect language quality manually.
This tests raw model inference, not the complete JARVIS prompt/search/voice
pipeline. No PC actions, chat memory writes or internet searches are performed.
Run ollama ps separately to inspect CPU/GPU placement. No actual benchmark
measurements were obtained in the development environment.

Microphone language: choose auto, en, hi or te before recording. Hindi may transcribe Hinglish into Devanagari; review before sending. The CPU model is reused.

OPTIONAL REMOTE CHAT PREVIEW
After setup, run .venv\Scripts\python.exe jarvis_remote.py (use the virtual environment created by setup_windows.bat). Open http://127.0.0.1:8765/ on the PC and enter the printed session token. For Android, an independently configured authenticated SSH tunnel is required: forward Android local port 8765 to PC 127.0.0.1:8765, then open the same URL in the Android browser. Do not expose this HTTP service or Ollama directly to LAN/internet. The server binds only to loopback, uses a fresh token per launch, disables PC actions, and keeps separate in-memory chat history. This is text-only and single-client; no Android native app or tunnel setup is included. Stop with Ctrl+C. Tests use a real loopback HTTP server with mocked AI; Windows, Android, SSH and live Ollama remain unverified.

Remote hardening: rejects cross-origin POSTs and ambiguous HTTP body framing; adds browser security headers. Still loopback only; SSH tunnel required.

Microphone selection: click Refresh next to Microphone, then select the input
by its device index/name (e.g. Microphone Array or Bluetooth headset). System
default remains the initial setting. Record and review before sending. If a
Bluetooth device disconnects, refresh and select another input. Device lists
and actual recording still require validation on Windows.

Microphone compatibility: if 16 kHz input settings are rejected by PortAudio, capture at the selected device default rate and resample to 16 kHz before Whisper. Run setup_windows.bat again to install scipy. Actual Windows devices still require validation.

Recording duration: select 3, 6, 12 or 20 seconds before recording. Default remains 6 seconds. Review the transcript before sending.

Hardware diagnostics (optional): after setup, send JARVIS a message to load the
model, then run hardware_check.bat while it is still loaded. This reports NVIDIA
memory and Ollama's reported model VRAM residency. An empty loaded_models list
means no model is currently loaded; it does not mean GPU failure. The residency
percentage is a memory ratio, not GPU utilization or generation speed. Run
jarvis_benchmark.py separately for generation speed. No settings are changed.

Microphone signal diagnostics: run mic_check.bat and speak normally for six
seconds. For a specific device, run mic_check.bat --list, then e.g.
mic_check.bat --device 1 --seconds 6 from Command Prompt. This uses the same
capture/resampling path as JARVIS without loading Whisper or saving/uploading
audio. Compare RMS dBFS and peak across devices; below_jarvis_peak_threshold
means the existing recognizer would reject the recording as too quiet.
Possible clipping is a heuristic (0.1% of samples at or above 0.99 full scale),
not a diagnosis. Resampling may affect peaks. A healthy signal does not prove
speech recognition accuracy. No actual microphone was tested in development.

Multilingual routing update:
Hindi script weather/news/price and explicit search requests now trigger web search.
Telugu clock/date matching is restricted to standalone questions so train schedules
and dated news are not mistaken for local clock requests. Hindi standalone clock/date
questions also work locally. These are heuristic rules, not full intent understanding.
Run python -m unittest test_multilingual_routing -v for seven offline regression tests.

Search resilience update: malformed rows are skipped individually; snippets capped at 1200 characters, titles at 300, URLs at 2048. URL deduplication preserves path/query case and ignores fragments. Tests use mocked search results, not live web.

Performance timing update: run benchmark_windows.bat with Ollama running and
model jarvis installed. It saves UTF-8 benchmark_results.jsonl (overwrites the
previous report). Each language is tested twice; attempt 2 is a warm comparison,
not a guaranteed cold/warm experiment because the model may already be loaded.
load_seconds, prompt_eval_seconds, eval_seconds and total_seconds are Ollama
reported durations; wall_seconds includes client overhead. Missing metrics are
null. This is an isolated text benchmark, not end-to-end voice or search timing.

Voice draft protection update:
Recording now requires an empty message field, preventing accidental replacement
of unsent text. The message field is disabled during capture and restored on
completion or error. Keyboard submission respects the disabled Send button.
Windows GUI smoke test: type an unsent Telugu/Hindi draft and press Record;
verify draft remains. Clear it, record, verify transcript can be edited. Repeat
with microphone disconnected and verify input becomes editable again.

Voice capture integrity: PortAudio input overflow now rejects the affected recording before transcription. Retry or close competing audio apps. Hardware behavior remains unverified.

Capture validation: reject empty, truncated or non-finite microphone samples before Whisper. Existing language-switch test now uses realistic synthetic samples.

Shared language update: automatic online/offline speech now selects Hindi voices for Roman Hinglish using the existing chat language detector. Text is not transliterated; pronunciation depends on the voice. Explicit speech language selection still overrides auto.

Language routing update: ambiguous Roman Hindi tokens shared with English now require additional Hindi evidence. Very short ambiguous utterances may default to English; use manual speech language if necessary.

Offline voice compatibility update: accepts zero-padded and 0x-prefixed hexadecimal Windows SAPI language IDs and semicolon-separated language IDs. No fallback to an unrelated language. Tested with synthetic voice metadata; installed Windows voices still require local verification.

Search resilience: if a streaming search provider fails after yielding valid results, retain those results. If no valid evidence was received, report SEARCH_ERROR. Live provider behavior has not been verified.

Startup diagnostics update: the doctor now lists NumPy and SciPy explicitly
for microphone capture/resampling and rejects malformed Ollama model listings.
A found module is not proof that its native libraries or audio devices work;
use mic_check.bat for actual capture. NumPy is now declared directly because
voice capture imports it, rather than relying on a transitive dependency.

Benchmark configuration: the benchmark CLI now honors JARVIS_NUM_PREDICT
(the same 64–2048 range and default 192 as desktop), or accepts an explicit
--num-predict 512 override. Each successful JSONL row includes model and
num_predict so runs can be compared. For example, from Command Prompt:
.venv\Scripts\python.exe -X utf8 jarvis_benchmark.py --repeat 2 --num-predict 512
This changes only the benchmark request, not the desktop configuration.

Microphone fallback validation: invalid native sample rates are rejected before
recording; resampled audio must contain the expected 16 kHz sample count and
finite values before transcription. If this fails, select another input device
or check its Windows sound settings. No actual Windows microphone was tested.

Ollama connection, timeout and empty-response notices now follow the selected
response language (English, Hindi, Hinglish or Telugu). Unexpected errors retain
the original diagnostic detail, which may be in English.

Hardware diagnostics: malformed Ollama /api/ps model lists are reported as errors; boolean byte counts are not treated as GPU memory measurements.

Local voice recognition smoke test (interactive, Windows CMD):
  .venv\Scripts\python.exe -X utf8 jarvis_voice_check.py --language hi --expected Hindi --repeat 2
Use --language en/te/auto for other speech languages, and --device INDEX
from mic_check.bat device listing if needed. The first trial may download/load
Whisper Small; subsequent trials reuse the model. Timing includes recording,
model loading and transcription. Text language matching is heuristic, not a
word accuracy score. Hindi/Hinglish speech may be transcribed in Devanagari.
No audio is saved or sent by this script; transcripts are printed locally.

Voice accuracy check: optionally add --reference "hello how are you" to
jarvis_voice_check.py and speak that exact sentence. word_error_rate is the
fraction of reference words requiring edits (0 is exact; 1 is 100%; may exceed
1 with insertions). Case and punctuation are ignored. Use the expected output
script: Roman Hindi and Devanagari are not treated as equivalent. This is a
whitespace-token metric, not semantic accuracy. No pass threshold is imposed.
