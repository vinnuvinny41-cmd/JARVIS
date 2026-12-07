"""Local microphone signal check; no transcription, upload or saved audio."""
import argparse
import json
import numpy as np
from jarvis_voice import VoiceInput


def signal_report(audio):
    samples = np.asarray(audio, dtype=np.float64).reshape(-1)
    if not samples.size or not np.isfinite(samples).all():
        raise ValueError('Empty or invalid microphone samples')
    peak = float(np.max(np.abs(samples)))
    rms = float(np.sqrt(np.mean(samples ** 2)))
    clipped = float(np.mean(np.abs(samples) >= .99))
    return {'seconds': round(samples.size / 16000, 3), 'peak': peak,
            'rms': rms, 'rms_dbfs': round(20 * np.log10(max(rms, 1e-12)), 1),
            'clipped_percent': round(100 * clipped, 2),
            'below_jarvis_peak_threshold': peak < .003,
            'possible_clipping': clipped >= .001}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--list', action='store_true', help='List input device indices')
    parser.add_argument('--device', type=int, default=None)
    parser.add_argument('--seconds', type=int, choices=range(1, 31), default=6)
    args = parser.parse_args()
    import sounddevice as sd
    if args.list:
        for index, name in VoiceInput.input_devices():
            print(f'{index}: {name}')
        return
    print(f'Speak normally for {args.seconds} seconds...', flush=True)
    audio = VoiceInput(seconds=args.seconds, device=args.device)._record(sd)
    print(json.dumps(signal_report(audio), indent=2))
    print('Signal metrics only; speech recognition accuracy is not measured.')


if __name__ == '__main__':
    main()
