"""Desktop adapter for the existing v40.11 engine; Python Tkinter."""
import queue
import threading
import tkinter as tk
from tkinter import ttk
from tkinter.scrolledtext import ScrolledText

def recording_blocked(busy, button_state, draft):
    """Protect unsent text and prevent overlapping recordings."""
    if busy or button_state == 'disabled':
        return 'busy'
    if draft.strip():
        return 'draft'
    return None

class Session:
    def __init__(self, engine):
        self.engine = engine
        self.history = []
        self.memory = None
        self.events = queue.Queue()
        self.lock = threading.Lock()

    def _start_worker(self, work):
        try:
            threading.Thread(target=work, daemon=True).start()
        except Exception as exc:
            self.lock.release()
            self.events.put(('error', 'Could not start worker: '+str(exc)))
            self.events.put(('done', None))
            return False
        return True

    def listen(self, recognizer):
        if not self.lock.acquire(blocking=False):
            return False
        def work():
            try:
                self.events.put(('status', 'Recording / transcribing…'))
                text = recognizer.transcribe().strip()
                if not text:
                    raise RuntimeError('No speech recognized. Try again.')
                self.events.put(('transcript', text))
            except Exception as exc:
                self.events.put(('error', str(exc)))
            finally:
                self.lock.release()
                self.events.put(('done', None))
        return self._start_worker(work)

    def submit(self, text, allow_actions=False, speaker=None):
        if not text.strip() or not self.lock.acquire(blocking=False):
            return False
        def work():
            try:
                answer = self.engine(text, self.history, allow_actions=allow_actions,
                                     on_status=lambda s: self.events.put(('status', s)))
                self.events.put(('answer', answer))
                if self.memory is not None:
                    try: self.memory.save(self.history)
                    except Exception as exc: self.events.put(('error', 'Memory save failed: '+str(exc)))
                if speaker is not None:
                    try:
                        self.events.put(('status', 'Speaking…'))
                        speaker.speak(answer)
                    except Exception as exc: self.events.put(('error', 'Speech unavailable: '+str(exc)))
            except Exception as exc:
                self.events.put(('error', str(exc)))
            finally:
                self.lock.release()
                self.events.put(('done', None))
        return self._start_worker(work)

def main():
    from jarvis_online_v40_11 import process_turn, _cleanup_wa_session
    root = tk.Tk()
    root.title('JARVIS | Desktop')
    root.geometry('820x720')
    root.minsize(640, 640)
    session = Session(process_turn)
    from jarvis_voice import VoiceInput
    voice = VoiceInput()
    input_language = tk.StringVar(value='auto')
    from jarvis_memory import Memory
    memory = Memory()
    log = ScrolledText(root, wrap='word', state='disabled', font=('Segoe UI', 12))
    log.pack(fill='both', expand=True, padx=16, pady=16)
    status = tk.StringVar(value='Ready')
    actions = tk.BooleanVar(value=False)
    ttk.Checkbutton(root, text='Allow PC actions for next typed message', variable=actions).pack(anchor='w', padx=16)
    remember = tk.BooleanVar(value=False)
    def toggle_memory():
        if session.lock.locked():
            remember.set(session.memory is not None); return
        if remember.get():
            try:
                saved = memory.load()
                if saved and not session.history: session.history[:] = saved
                session.memory = memory
            except Exception as exc:
                remember.set(False); status.set('Memory load failed: '+str(exc))
        else:
            session.memory = None
    def clear_memory():
        if session.lock.locked(): return
        try:
            memory.clear(); session.history.clear(); status.set('Conversation memory cleared')
        except Exception as exc: status.set('Memory clear failed: '+str(exc))
    ttk.Checkbutton(root, text='Remember recent chat on this PC (plain text)', variable=remember, command=toggle_memory).pack(anchor='w', padx=16)
    ttk.Button(root, text='Clear conversation memory', command=clear_memory).pack(anchor='w', padx=16)
    from jarvis_speech import SpeechOutput
    from jarvis_offline_speech import OfflineSpeech
    speech_mode = tk.StringVar(value='off')
    speech_language = tk.StringVar(value='auto')
    ttk.Label(root, text='Speech mode (online sends reply text to speech service)').pack(anchor='w', padx=16)
    ttk.Combobox(root, textvariable=speech_mode, values=('off','offline','online'), state='readonly', width=12).pack(anchor='w', padx=16)
    ttk.Combobox(root, textvariable=speech_language, values=('auto','en','hi','te'), state='readonly', width=8).pack(anchor='w', padx=16)
    entry = ttk.Entry(root, font=('Segoe UI', 12))
    entry.pack(fill='x', padx=16, pady=8)
    def append(text):
        log.configure(state='normal'); log.insert('end', text+'\n\n'); log.see('end'); log.configure(state='disabled')
    def send(event=None):
        text = entry.get().strip()
        if session.lock.locked() or str(send_button.cget('state')) == 'disabled': return
        if session.submit(text, actions.get(), ({'offline': OfflineSpeech, 'online': SpeechOutput}[speech_mode.get()](speech_language.get()) if speech_mode.get() != 'off' else None)):
            actions.set(False); append('You: '+text); entry.delete(0,'end'); send_button.configure(state='disabled'); mic_button.configure(state='disabled'); status.set('Working…')
    send_button = ttk.Button(root, text='Send', command=send)
    send_button.pack(pady=4)
    ttk.Label(root, text='Microphone language (Hindi for Hinglish speech)').pack(anchor='w', padx=16)
    ttk.Combobox(root, textvariable=input_language, values=('auto','en','hi','te'), state='readonly', width=8).pack(anchor='w', padx=16)
    device_choice = tk.StringVar(value='System default')
    device_row = ttk.Frame(root)
    device_row.pack(fill='x', padx=16, pady=4)
    ttk.Label(device_row, text='Microphone').pack(side='left')
    device_box = ttk.Combobox(device_row, textvariable=device_choice, state='readonly', width=40)
    device_box.pack(side='left', padx=8, fill='x', expand=True)
    devices = {'System default': None}
    def refresh_devices():
        if session.lock.locked(): return
        try:
            found = voice.input_devices()
            devices.clear(); devices['System default'] = None
            devices.update({f'{i}: {name}': i for i, name in found})
            device_box.configure(values=list(devices))
            if device_choice.get() not in devices: device_choice.set('System default')
            status.set('Microphone list refreshed')
        except Exception as exc:
            status.set('Microphone discovery failed: '+str(exc))
    ttk.Button(device_row, text='Refresh', command=refresh_devices).pack(side='left')
    device_box.configure(values=list(devices))
    duration = tk.StringVar(value='6')
    ttk.Label(root, text='Recording duration (seconds)').pack(anchor='w', padx=16)
    ttk.Combobox(root, textvariable=duration, values=('3','6','12','20'), state='readonly', width=8).pack(anchor='w', padx=16)
    def listen():
        blocked = recording_blocked(session.lock.locked(), str(mic_button.cget('state')), entry.get())
        if blocked == 'busy': return
        if blocked == 'draft':
            status.set('Send or clear your draft before recording.'); return
        voice.seconds = int(duration.get())
        voice.device = devices.get(device_choice.get())
        voice.language = None if input_language.get() == 'auto' else input_language.get()
        if session.listen(voice):
            actions.set(False)
            entry.configure(state='disabled')
            send_button.configure(state='disabled')
            mic_button.configure(state='disabled')
    mic_button = ttk.Button(root, text='Record voice (review before sending)', command=listen)
    mic_button.pack(pady=4)
    ttk.Label(root, textvariable=status).pack(pady=8)
    entry.bind('<Return>', send)
    def poll():
        while True:
            try: kind, value = session.events.get_nowait()
            except queue.Empty: break
            if kind == 'status': status.set(value)
            elif kind == 'answer': append('JARVIS: '+str(value))
            elif kind == 'transcript':
                actions.set(False); entry.configure(state='normal'); entry.delete(0,'end'); entry.insert(0,value)
            elif kind == 'error': append('Error: '+value)
            elif kind == 'done' and not session.lock.locked():
                status.set('Ready'); entry.configure(state='normal'); send_button.configure(state='normal'); mic_button.configure(state='normal')
        root.after(80, poll)
    def close():
        if session.lock.locked():
            status.set('Wait for the current request before closing.'); return
        try: _cleanup_wa_session()
        finally: root.destroy()
    root.protocol('WM_DELETE_WINDOW', close)
    root.after(80, poll); entry.focus_set(); root.mainloop()

if __name__ == '__main__': main()
