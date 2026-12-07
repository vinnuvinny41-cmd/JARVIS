"""Opt-in local speech recognition smoke test; no saved audio or PC actions."""
import argparse
import json
import time
import unicodedata


def word_error_rate(reference, transcript):
    """Whitespace-token WER; ignore case and Unicode punctuation."""
    def words(value):
        value = unicodedata.normalize("NFC", value).casefold()
        return "".join(" " if unicodedata.category(c).startswith("P") else c for c in value).split()
    ref, hyp = words(reference), words(transcript)
    if not ref:
        raise ValueError("Reference must contain at least one word.")
    row = list(range(len(hyp) + 1))
    for i, a in enumerate(ref, 1):
        next_row = [i]
        for j, b in enumerate(hyp, 1):
            next_row.append(min(row[j] + 1, next_row[-1] + 1, row[j-1] + (a != b)))
        row = next_row
    return row[-1] / len(ref)
from jarvis_voice import VoiceInput
from jarvis_language import detect_language


def check(recognizer, expected, clock=time.perf_counter, reference=None):
    start = clock()
    text = recognizer.transcribe()
    elapsed = clock() - start
    detected = detect_language(text) if text.strip() else None
    return {'transcript': text, 'detected_text_language': detected,
            'expected_text_language': expected,
            'language_match': detected == expected if expected else None,
            'speech_detected': bool(text.strip()),
            'word_error_rate': word_error_rate(reference, text) if reference is not None else None,
            'elapsed_seconds_including_recording': round(elapsed, 3)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--device', type=int)
    parser.add_argument('--seconds', type=int, choices=range(1,31), default=6)
    parser.add_argument('--language', choices=['auto','en','hi','te'], default='auto')
    parser.add_argument('--expected', choices=['English','Hindi','Hinglish','Telugu'])
    parser.add_argument('--repeat', type=int, choices=range(1,6), default=2)
    parser.add_argument('--reference', help='Exact sentence to speak, in the expected transcript script')
    args = parser.parse_args()
    if args.reference is not None:
        try:
            word_error_rate(args.reference, '')
        except ValueError as exc:
            parser.error(str(exc))
    voice = VoiceInput(seconds=args.seconds, device=args.device,
                       language=None if args.language == 'auto' else args.language)
    failed = False
    for i in range(args.repeat):
        input(f'Trial {i+1}: press Enter, then speak for {args.seconds} seconds. ')
        try:
            result = check(voice, args.expected, reference=args.reference)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            failed |= not result['speech_detected'] or result['language_match'] is False
        except Exception as exc:
            print(f'Voice check failed: {exc}')
            failed = True
    return int(failed)


if __name__ == '__main__':
    raise SystemExit(main())
