"""Opt-in local Ollama benchmark; no internet search, PC actions or saved chat."""
import argparse
import json
import os
import time
from urllib.request import Request, urlopen

PROMPTS = {'en': 'Explain gravity in two short sentences in English.',
           'hi': 'गुरुत्वाकर्षण को दो छोटे हिंदी वाक्यों में समझाओ।',
           'hinglish': 'Gravity kya hai? Roman Hinglish mein do chhote sentences likho.',
           'te': 'గురుత్వాకర్షణ అంటే ఏమిటి? రెండు చిన్న తెలుగు వాక్యాలలో చెప్పండి.'}


def output_limit(value):
    try:
        return max(64, min(2048, int(value)))
    except (ValueError, TypeError):
        return 192


def measure(language, model='jarvis', opener=urlopen, clock=time.monotonic, num_predict=192):
    num_predict = output_limit(num_predict)
    payload = {'model': model, 'messages': [{'role': 'user', 'content': PROMPTS[language]}],
               'stream': False, 'keep_alive': '10m', 'options': {'num_predict': num_predict, 'temperature': 0.2}}
    req = Request('http://127.0.0.1:11434/api/chat', data=json.dumps(payload).encode(),
                  headers={'Content-Type': 'application/json'})
    start = clock()
    with opener(req, timeout=120) as response:
        data = json.load(response)
    elapsed = clock() - start
    if not isinstance(data, dict) or not isinstance(data.get('message'), dict):
        raise ValueError('Invalid Ollama response structure')
    answer = data['message'].get('content')
    if not isinstance(answer, str) or not answer.strip():
        raise ValueError('Empty or invalid model response')
    count, duration = data.get('eval_count'), data.get('eval_duration')
    rate = count * 1e9 / duration if type(count) is int and type(duration) is int and duration > 0 and count >= 0 else None
    return {'language': language, 'model': model, 'num_predict': num_predict, 'wall_seconds': round(elapsed, 3), 'tokens_per_second': round(rate, 2) if rate is not None else None,
            'done_reason': data.get('done_reason'), 'answer': answer,
            **{key + '_seconds': round(data[key + '_duration'] / 1e9, 3)
               if type(data.get(key + '_duration')) is int and data[key + '_duration'] >= 0 else None
               for key in ('load', 'prompt_eval', 'eval', 'total')}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', default='jarvis')
    parser.add_argument('--repeat', type=int, choices=range(1, 6), default=1, help='Repeat each prompt to compare warm requests')
    parser.add_argument('--num-predict', type=int, choices=range(64, 2049), metavar='64..2048',
                        default=output_limit(os.getenv('JARVIS_NUM_PREDICT', '192')),
                        help='Output token limit; defaults to desktop environment setting')
    args = parser.parse_args()
    failed = False
    for language in PROMPTS:
        try:
            for attempt in range(1, args.repeat + 1):
                result = measure(language, args.model, num_predict=args.num_predict)
                result['attempt'] = attempt
                print(json.dumps(result, ensure_ascii=False), flush=True)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            failed = True
            print(json.dumps({'language': language, 'error': str(exc)}, ensure_ascii=False), flush=True)
            if isinstance(exc, OSError): break
    return int(failed)

if __name__ == '__main__':
    raise SystemExit(main())
