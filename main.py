import math
import os
import random
import struct
import time
import wave

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label

SR = 44100


def get_out_dir():
    pub = "/sdcard/Download/MiharSampleMaker"
    try:
        os.makedirs(pub, exist_ok=True)
        return pub
    except Exception:
        fallback = os.path.join(os.getcwd(), "samples_out")
        os.makedirs(fallback, exist_ok=True)
        return fallback


def save_wav(path, samples):
    with wave.open(path, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        buf = bytearray()
        for s in samples:
            v = max(-32767, min(32767, int(s * 32767)))
            buf += struct.pack("<h", v)
        wf.writeframes(buf)


def gen_kick(dur=0.4):
    n = int(SR * dur)
    phase = 0.0
    out = []
    for i in range(n):
        t = i / SR
        freq = 48.0 + 115.0 * math.exp(-t * 18.0)
        phase += 2.0 * math.pi * freq / SR
        out.append(math.sin(phase) * math.exp(-t * 8.0) * 0.9)
    return out


def gen_snare(dur=0.28):
    n = int(SR * dur)
    phase = 0.0
    out = []
    for i in range(n):
        t = i / SR
        phase += 2.0 * math.pi * 185.0 / SR
        tone = math.sin(phase) * math.exp(-t * 22.0) * 0.4
        noise = (random.random() * 2.0 - 1.0) * math.exp(-t * 12.0) * 0.65
        out.append(tone + noise)
    return out


def gen_hihat(dur=0.12):
    n = int(SR * dur)
    prev = 0.0
    out = []
    for i in range(n):
        t = i / SR
        w = random.random() * 2.0 - 1.0
        hp = w - prev
        prev = w
        out.append(hp * math.exp(-t * 50.0) * 0.5)
    return out


def gen_bass(freq=110.0, dur=0.65):
    n = int(SR * dur)
    out = []
    for i in range(n):
        t = i / SR
        sig = 0.75 * math.sin(2 * math.pi * freq * t) + 0.25 * math.sin(2 * math.pi * freq * 2 * t)
        out.append(sig * math.exp(-t * 4.5) * 0.7)
    return out


class SampleUI(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=16, spacing=12, **kwargs)
        self.status = Label(text="Siap buat sample WAV offline")
        self.add_widget(self.status)

        for label, fn in [
            ("Buat Kick WAV", gen_kick),
            ("Buat Snare WAV", gen_snare),
            ("Buat Hi-Hat WAV", gen_hihat),
            ("Buat Bass A2 WAV", lambda: gen_bass(110.0)),
        ]:
            btn = Button(text=label, size_hint_y=None, height=110)
            btn.bind(on_press=lambda _, l=label, f=fn: self.make_file(l, f))
            self.add_widget(btn)

    def make_file(self, label, fn):
        tag = label.split()[1].lower()
        fname = f"{tag}_{int(time.time())}.wav"
        out_path = os.path.join(get_out_dir(), fname)
        save_wav(out_path, fn())
        self.status.text = f"Tersimpan:\n{out_path}"


class MiharSampleApp(App):
    def build(self):
        return SampleUI()


if __name__ == "__main__":
    MiharSampleApp().run()
