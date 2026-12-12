"""Bounded, opt-in wake phrase capture. Recognition produces a draft only."""
import re
import threading

from jarvis_voice import QuietInputError


WAKE_PREFIX = re.compile(
    r'\A(?:(?:hey|ok|okay|हे|ओके)[\s,]+)?'
    r'(?:jarvis|जार्विस|जारविस|జార్విస్)(?=$|[\s,:;.!?।-])[\s,:;.!?।-]*',
    re.IGNORECASE,
)


def wake_draft(text):
    text = text.strip()
    match = WAKE_PREFIX.match(text)
    return text[match.end():].strip() if match else ''


class WakePhraseNotice(RuntimeError):
    """Expected end of an opt-in listening window without a draft."""


class WakePhraseCapture:
    def __init__(self, recognizer, attempts=4):
        if type(attempts) is not int or not 1 <= attempts <= 4:
            raise ValueError('Wake phrase capture allows 1 to 4 chunks.')
        self.recognizer = recognizer
        self.attempts = attempts
        self.stopped = threading.Event()

    def stop(self):
        self.stopped.set()

    def transcribe(self):
        for _ in range(self.attempts):
            if self.stopped.is_set():
                break
            try:
                text = self.recognizer.transcribe()
            except QuietInputError:
                continue
            if self.stopped.is_set():
                break
            draft = wake_draft(text)
            if draft:
                return draft
        if self.stopped.is_set():
            raise WakePhraseNotice('Wake phrase listening stopped.')
        raise WakePhraseNotice('No wake phrase followed by a request was heard.')
