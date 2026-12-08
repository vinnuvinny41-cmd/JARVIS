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

### Getting Started

1. Download or clone this repository.
2. Install Python and Ollama.
3. Open PowerShell and run `ollama list`. If you already have a model named `jarvis`, continue. For a fresh install, run `ollama pull qwen2.5:3b`, then `ollama cp qwen2.5:3b jarvis`.
4. Run `setup_windows.bat`.
5. Run `start_windows.bat`.

The setup script creates an isolated Python virtual environment and installs the required dependencies.

## Diagnostics

The repository includes tools for:

- Hardware compatibility checks
- Microphone signal testing
- Local AI performance benchmarking
- Voice recognition diagnostics
- Application readiness checks

## Testing

Run the regression test suite from the configured Python environment:

```bash
python -m unittest discover -v
```

## Privacy and Security

- Local AI inference through Ollama.
- Optional conversation memory stored locally.
- Online speech and web search require external services.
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
- [ ] Wake-word detection
- [x] Automated Windows tests on Python 3.11 and 3.12
- [ ] Stable public release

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
