"""Read-only startup diagnostics; never installs or downloads anything."""
import importlib.util
import json
import platform
import sys
from urllib.request import urlopen


def inspect_ollama(opener=urlopen):
    try:
        with opener('http://127.0.0.1:11434/api/tags', timeout=4) as response:
            data = json.load(response)
        models = data['models']
        if not isinstance(models, list):
            raise ValueError('models must be a list')
        names = [m['name'] for m in models]
        if any(not isinstance(name, str) or not name.strip() for name in names):
            raise ValueError('invalid model name')
        return any(n in ('jarvis', 'jarvis:latest') for n in names), ', '.join(names) or 'No models installed'
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return False, f'Ollama unavailable or invalid response: {exc}'


def main():
    print('Python:', sys.version.split()[0], '| OS:', platform.system())
    required = ('tkinter', 'requests', 'ddgs')
    optional = ('numpy', 'scipy', 'sounddevice', 'faster_whisper', 'edge_tts', 'pygame', 'pyttsx3', 'pyautogui')
    missing = []
    for name in required + optional:
        present = importlib.util.find_spec(name) is not None
        print(f'{name}: {"found" if present else "missing"}')
        if not present and name in required:
            missing.append(name)
    ready, detail = inspect_ollama()
    print('Ollama jarvis model:', 'found' if ready else 'NOT READY', '|', detail)
    if missing:
        print('Install requirements or repair Python/Tkinter before launching.')
    if not ready:
        print('Start Ollama and restore your existing jarvis model; do not overwrite it.')
    return int(bool(missing) or not ready)


if __name__ == '__main__':
    raise SystemExit(main())
