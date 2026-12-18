"""An original five-bar instrumental cue, with air and paper sounds at the crossings."""

from math import tau

import numpy as np
from scipy.signal import butter, sosfilt
from stage import RATE


def compose():
    rng = np.random.default_rng(21)
    bus = np.zeros((10 * RATE, 2))
    air = np.zeros_like(bus)

    def put(at, wave, pan=0, track=bus):
        i = round(at * RATE)
        section = track[i : i + len(wave)]
        a = np.asarray(pan) * 0.5 + 0.5
        section += (wave[:, None] * np.stack([np.sqrt(1 - a), np.sqrt(a)], axis=-1))[: len(section)]

    def tone(at, midi, length, level, pan=0, *, soft=False):
        # A rounded tine with two partials that disappear before the fundamental.
        t = np.arange(round(length * RATE)) / RATE
        p = tau * (440 * 2 ** ((midi - 69) / 12)) * t
        decay = np.exp(-4 * t / length)
        voice = np.sin(p + (0.16 if soft else 0.89) * np.sin(2 * p) * decay)
        voice += 0.24 * np.sin(p * 2.005) * decay + 0.08 * np.sin(p * 3.01) * decay**2
        attack = 0.030 if soft else 0.003
        env = decay * (1 - np.exp(-t / attack)) * np.clip((length - t) * 36, 0, 1)
        put(at, voice * level * env, pan)

    # Dmaj9, Bm9, Gmaj9, A6, D6/9. Leave the fourth beat of the last bar open.
    for bar, (bass, chord) in enumerate(
        [
            (38, [54, 57, 61, 64]),
            (35, [54, 57, 61, 62]),
            (31, [54, 57, 59, 62]),
            (33, [52, 57, 59, 61]),
            (38, [54, 57, 59, 64]),
        ]
    ):
        start = bar * 2
        for j, note in enumerate(chord):
            tone(start + 0.024 * j, note, 2, 0.23, (j - 1.5) * 0.34, soft=True)
            if bar < 4:
                tone(start + 0.746 + 0.011 * j, note + 12, 0.47, 0.09, (1.5 - j) * 0.32)
        tone(start, bass, 1.56, 0.6, soft=True)
        if bar < 4:
            tone(start + 1.25, bass + 12, 0.53, 0.29, soft=True)
            tone(start + 1.51, bass + 7, 0.44, 0.19, soft=True)
    for beat, note, hold in [
        (0.03, 69, 0.35),
        (0.27, 73, 0.34),
        (0.51, 76, 0.55),
        (1, 78, 0.87),
        (1.75, 76, 0.35),
        (2, 81, 1),
        (2.75, 78, 0.5),
        (3, 76, 0.48),
        (3.5, 73, 0.47),
        (4, 74, 0.85),
        (4.75, 71, 0.38),
        (5, 69, 0.62),
        (5.5, 66, 0.47),
        (6, 69, 0.37),
        (6.25, 73, 0.36),
        (6.5, 76, 0.62),
        (7.25, 73, 0.44),
        (7.5, 81, 0.6),
        (8, 78, 0.8),
        (8.5, 76, 0.47),
        (8.75, 74, 1.22),
    ]:
        tone(beat, note, hold, 0.32, 0.17 * np.sin(beat * 3))

    # Low drum, muted rim taps and a syncopated shaker.
    t = np.arange(round(0.32 * RATE)) / RATE
    for i in range(18):
        at = 0.5 * i
        if i % 2 == 0:
            drum = np.sin(tau * (53 * t + 2.4 * (1 - np.exp(-44 * t)))) * np.exp(-17 * t)
            put(at, 0.38 * drum)
        else:
            tap = rng.normal(size=t.size) * 0.16 + 0.4 * np.sin(tau * 840 * t)
            put(at, tap * np.exp(-80 * t), -0.18)
        noise = np.diff(rng.normal(size=t.size + 1))
        put(at + 0.265, noise * 0.045 * np.exp(-57 * t), (-1) ** i * 0.36)

    # Each flight has a stereo pass and a falling pitch as it passes.
    for at, length, pan, level in [
        (0, 1.18, 0.86, 0.11),
        (1.66, 0.85, 0.46, 0.18),
        (3.62, 0.93, -0.88, 0.22),
        (5.46, 0.82, -0.42, 0.16),
        (7.03, 0.56, 0.63, 0.1),
        (7.64, 1.17, 0.88, 0.15),
    ]:
        x = np.linspace(0, 1, round(length * RATE))
        noise = rng.standard_normal(len(x))
        sweep = sosfilt(butter(2, [380, 3900], "bandpass", fs=RATE, output="sos"), noise)
        sweep += 0.15 * np.sin(tau * length * (490 * x - 120 * x * x))
        put(at, level * np.sin(np.pi * x) ** 4 * sweep, pan * (2 * x - 1), air)

    for delay, gain in [(0.135, 0.095), (0.263, 0.06), (0.391, 0.035)]:
        j = round(delay * RATE)
        bus[j:] += gain * bus[:-j, ::-1]
    return np.tanh(bus + air).astype("f")
