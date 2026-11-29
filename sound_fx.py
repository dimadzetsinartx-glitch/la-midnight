import os
import math
import wave
import struct
import random
from kivy.app import App
from kivy.clock import Clock
from kivy.core.audio import SoundLoader


def make_wav(filename, duration, sample_fn, overwrite=False):
    if os.path.exists(filename) and not overwrite:
        return
    rate = 22050
    total = int(rate * duration)
    with wave.open(filename, "w") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(rate)
        frames = bytearray()
        for i in range(total):
            t = i / rate
            val = max(-1.0, min(1.0, sample_fn(t, duration)))
            frames += struct.pack("<h", int(val * 24000))
        f.writeframes(frames)


def synthwave_track(t, d):
    bpm = 124.0
    beat = (t * bpm) / 60.0
    step = int(beat * 4) % 32
    b_frac = beat % 1.0
    s_frac = (beat * 4) % 1.0

    kick = math.sin(2 * math.pi * (135 * math.exp(-b_frac * 18) + 38) * b_frac) * math.exp(-b_frac * 7) * 0.5
    snare = (random.uniform(-1, 1) * 0.7 + math.sin(2 * math.pi * 190 * b_frac) * 0.3) * math.exp(-b_frac * 14) * 0.4 if (int(beat) % 2 == 1 and b_frac < 0.35) else 0.0
    hat = random.uniform(-1, 1) * math.exp(-s_frac * 25) * (0.16 if step % 2 == 1 else 0.07)

    bass_notes = [55.0, 55.0, 65.41, 65.41, 43.65, 43.65, 49.0, 49.0]
    bf = bass_notes[(step // 4) % 8]
    saw = 2.0 * ((t * bf) % 1.0) - 1.0
    bass = (saw * 0.5 + math.sin(2 * math.pi * bf * t) * 0.5) * (0.32 if step % 2 == 1 else 0.16)

    arp_notes = [220.0, 261.63, 329.63, 392.0, 329.63, 261.63, 293.66, 349.23]
    arp = math.sin(2 * math.pi * arp_notes[step % 8] * t) * math.exp(-s_frac * 8) * 0.22
    return kick + snare + hat + bass + arp


def phonk_race_track(t, d):
    bpm = 148.0
    beat = (t * bpm) / 60.0
    step = int(beat * 4) % 32
    b_frac = beat % 1.0
    s_frac = (beat * 4) % 1.0

    kick = math.sin(2 * math.pi * (165 * math.exp(-b_frac * 22) + 42) * b_frac) * math.exp(-b_frac * 6) * 0.65
    snare = (random.uniform(-1, 1) * 0.8 + math.sin(2 * math.pi * 220 * b_frac) * 0.2) * math.exp(-b_frac * 16) * 0.55 if (int(beat) % 2 == 1 and b_frac < 0.3) else 0.0
    hat = random.uniform(-1, 1) * math.exp(-s_frac * 32) * (0.26 if step % 2 == 0 else 0.18)

    sub_notes = [41.20, 41.20, 41.20, 49.0, 36.71, 36.71, 43.65, 49.0]
    sf = sub_notes[(step // 4) % 8]
    sub_808 = math.tanh(2.4 * math.sin(2 * math.pi * sf * t)) * 0.42

    cow_pattern = [587.33, 0, 587.33, 698.46, 587.33, 0, 783.99, 698.46, 587.33, 0, 587.33, 523.25, 466.16, 0, 523.25, 587.33]
    cf = cow_pattern[step % 16]
    cowbell = (math.sin(2 * math.pi * cf * t) * 0.6 + math.sin(2 * math.pi * (cf * 1.48) * t) * 0.4) * math.exp(-s_frac * 11) * 0.32 if cf > 0 else 0.0
    return kick + snare + hat + sub_808 + cowbell


def hook_music_switcher(sounds):
    def attach(dt):
        app = App.get_running_app()
        if not app:
            Clock.schedule_once(attach, 0.2)
            return

        orig_start = app.start_race
        orig_menu = app.show_menu
        orig_toggle = app.toggle_sound

        def wrapped_start(*args, **kwargs):
            if sounds.get("bgm"):
                sounds["bgm"].stop()
            if getattr(app, "sound_on", True) and sounds.get("race_bgm"):
                sounds["race_bgm"].play()
            return orig_start(*args, **kwargs)

        def wrapped_menu(earned=0, *args, **kwargs):
            if sounds.get("race_bgm"):
                sounds["race_bgm"].stop()
            if getattr(app, "sound_on", True) and sounds.get("bgm") and sounds["bgm"].state != "play":
                sounds["bgm"].play()
            return orig_menu(earned, *args, **kwargs)

        def wrapped_toggle(*args, **kwargs):
            res = orig_toggle(*args, **kwargs)
            if not getattr(app, "sound_on", True):
                for k in ("bgm", "race_bgm"):
                    if sounds.get(k):
                        sounds[k].stop()
            return res

        app.start_race = wrapped_start
        app.show_menu = wrapped_menu
        app.toggle_sound = wrapped_toggle

    Clock.schedule_once(attach, 0.1)


def init_audio():
    make_wav("bgm.wav", 7.74, synthwave_track, overwrite=True)
    make_wav("race_bgm.wav", 6.48, phonk_race_track, overwrite=True)
    make_wav("cash.wav", 0.22, lambda t, d: 0.45 * math.sin(2 * math.pi * (880 if t < 0.1 else 1320) * t) * (1 - t / d), overwrite=True)
    make_wav("nitro.wav", 0.65, lambda t, d: 0.38 * (random.uniform(-1, 1) * 0.45 + math.sin(2 * math.pi * (110 + t * 280) * t) * 0.55), overwrite=True)
    make_wav("crash.wav", 0.5, lambda t, d: 0.65 * random.uniform(-1, 1) * (1 - t / d), overwrite=True)
    make_wav("siren.wav", 0.5, lambda t, d: 0.25 * math.sin(2 * math.pi * (650 + 250 * math.sin(2 * math.pi * 4 * t)) * t), overwrite=True)

    sounds = {
        "bgm": SoundLoader.load("bgm.wav"),
        "race_bgm": SoundLoader.load("race_bgm.wav"),
        "cash": SoundLoader.load("cash.wav"),
        "nitro": SoundLoader.load("nitro.wav"),
        "crash": SoundLoader.load("crash.wav"),
        "siren": SoundLoader.load("siren.wav")
    }
    for key in ("bgm", "race_bgm"):
        if sounds[key]:
            sounds[key].loop = True
            sounds[key].volume = 0.45
    if sounds["bgm"]:
        sounds["bgm"].play()
    hook_music_switcher(sounds)
    return sounds
