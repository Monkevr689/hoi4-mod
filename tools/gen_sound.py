#!/usr/bin/env python3
"""The superevent sound cue: an original sting, synthesised here (no samples, no recordings).

    python3 tools/gen_sound.py            # write sound/BUR_superevent_sting.wav
    python3 tools/gen_sound.py --check    # exit 1 if the file is missing or differs from what this writes

The sting is about 3.4 seconds: a low drum stroke, a struck bell with inharmonic partials and a slow
A-minor swell under it, mono, 44.1 kHz, 16-bit PCM WAV. The same input always gives the same bytes.
Licence: made for Iron Rose by this script (CREDITS.md).

The game does not play it yet. A sound has to be defined in a file under sound/ before an effect can
play it (`scoped_sound_effect`, modding wiki, Effect page), and that file's name and block have not
been checked against a game file. Until they are, gen_superevents.SOUND_VERIFIED stays False and the
mod ships only the audio (docs/PROGRESS.md, "MAKE IT REAL" Stage 4).
"""

from __future__ import annotations

import argparse
import io
import sys
import wave
from pathlib import Path

import numpy as np

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
OUT = "sound/BUR_superevent_sting.wav"
RATE = 44100
SECONDS = 3.4
PEAK = 0.70   # about -3 dBFS, so the game's own volume has room


def envelope(t: np.ndarray, attack: float, decay: float) -> np.ndarray:
    """Linear attack, then exponential decay with time constant `decay` seconds."""
    rise = np.clip(t / attack, 0.0, 1.0) if attack > 0 else np.ones_like(t)
    return rise * np.exp(-np.maximum(t - attack, 0.0) / decay)


def synth() -> np.ndarray:
    t = np.arange(int(RATE * SECONDS)) / RATE
    rng = np.random.default_rng(1954)
    # A low drum stroke: a falling sine and a short burst of darkened noise.
    pitch = 62.0 * np.exp(-t / 0.35) + 46.0
    drum = np.sin(2 * np.pi * np.cumsum(pitch) / RATE) * envelope(t, 0.004, 0.42)
    noise = np.convolve(rng.standard_normal(t.size), np.ones(24) / 24, mode="same")
    drum += 0.5 * noise * envelope(t, 0.002, 0.06)
    # A struck bell on A3, with partials that are not whole multiples (that is what makes it a bell).
    bell = np.zeros_like(t)
    for ratio, amp, decay in ((1.0, 1.0, 1.6), (2.0, 0.55, 1.1), (2.76, 0.4, 0.8), (5.4, 0.22, 0.45),
                              (8.93, 0.12, 0.25)):
        bell += amp * np.sin(2 * np.pi * 220.0 * ratio * t + ratio) * envelope(t - 0.05, 0.003, decay)
    bell *= t >= 0.05
    # A slow A-minor swell under both, slightly detuned so it breathes.
    swell = np.zeros_like(t)
    for freq in (110.0, 130.81, 164.81, 220.0):
        for detune in (-0.6, 0.6):
            swell += np.sin(2 * np.pi * (freq + detune) * t)
    swell *= envelope(t, 0.9, 1.3) / 8.0
    mix = 0.9 * drum + 0.45 * bell + 0.55 * swell
    fade = np.clip((SECONDS - t) / 0.4, 0.0, 1.0)          # no click at the end
    mix *= fade
    return mix / np.max(np.abs(mix)) * PEAK


def wav_bytes() -> bytes:
    pcm = np.round(synth() * 32767).astype("<i2").tobytes()
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(pcm)
    return buf.getvalue()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="exit 1 if the file is out of date")
    args = ap.parse_args(argv)
    data = wav_bytes()
    path = ROOT / OUT
    same = path.is_file() and path.read_bytes() == data
    if args.check:
        if not same:
            print(f"gen_sound: out of date: {OUT}")
        return 0 if same else 1
    if not same:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    print(f"gen_sound: {OUT} {'written' if not same else 'unchanged'} ({len(data) // 1024} KB, {SECONDS} s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
