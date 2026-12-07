"""Read-only local GPU and Ollama residency diagnostics; no model downloads."""
import json
import subprocess
from urllib.request import urlopen


def gpu_report(run=subprocess.run):
    try:
        result = run(['nvidia-smi', '--query-gpu=name,memory.total,memory.used,driver_version', '--format=csv,noheader,nounits'], capture_output=True, text=True, timeout=8, check=True)
        return {'gpus': [dict(zip(('name','total_mib','used_mib','driver'), [v.strip() for v in line.split(',')])) for line in result.stdout.splitlines() if line.strip()]}
    except (OSError, subprocess.SubprocessError) as exc:
        return {'error': str(exc)}


def residency_report(opener=urlopen):
    try:
        with opener('http://127.0.0.1:11434/api/ps', timeout=5) as response:
            models = json.load(response)['models']
        if not isinstance(models, list) or any(not isinstance(model, dict) for model in models):
            raise ValueError('Invalid Ollama loaded-model list')
        rows = []
        for model in models:
            size, vram = model.get('size'), model.get('size_vram')
            ratio = round(100*vram/size, 1) if type(size) is int and type(vram) is int and size > 0 and 0 <= vram <= size else None
            rows.append({'name': model.get('name'), 'size_bytes': size, 'vram_bytes': vram, 'reported_vram_percent': ratio})
        return {'loaded_models': rows}
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        return {'error': str(exc)}


if __name__ == '__main__':
    print(json.dumps({'nvidia': gpu_report(), 'ollama': residency_report()}, indent=2, ensure_ascii=True))
