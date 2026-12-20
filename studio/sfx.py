"""sfx — natural, event-synced sound effects, NO music (owner ANTI-BORING protocol, 20 Dec 2026).
Procedural (our own, no rights issues): modal synthesis for metal/glass, filtered noise for air/water/friction.
Build a track from simulation events: track(dur, [(t, "metal_hit", {"size": 0.6}), (t2, "gear_tick", {}), ...]) -> wav path.
Rules: SFX must match a visible event within ±1 frame; level ~-20 dB under the voice; loudnorm happens in the final mix."""
import numpy as np
from scipy.io import wavfile

SR = 48000
_rng = np.random.default_rng(7)


def _t(d): return np.arange(int(SR * d)) / SR


def _modal(freqs, decays, amps, dur):
    t = _t(dur); out = np.zeros_like(t)
    for f, k, a in zip(freqs, decays, amps):
        out += a * np.sin(2 * np.pi * f * t + _rng.uniform(0, 6.28)) * np.exp(-k * t)
    return out


def _noise(dur, lo=None, hi=None):
    n = _rng.normal(0, 1, int(SR * dur)); F = np.fft.rfft(n); fr = np.fft.rfftfreq(len(n), 1 / SR)
    if lo: F[fr < lo] = 0
    if hi: F[fr > hi] = 0
    return np.fft.irfft(F, len(n))


def metal_hit(size=0.5, hardness=1.0):
    """Steel parts striking (bigger size -> lower, longer). Inharmonic bar/plate modes."""
    f0 = 900 / (0.3 + size)
    ratios = [1, 2.76, 5.40, 8.93, 13.3]
    s = _modal([f0 * r for r in ratios], [6 / (0.2 + size) * (1 + i * 0.6) for i in range(5)], [1, .6, .4, .25, .15], 1.2 + size)
    click = _noise(0.01, lo=2000) * np.exp(-_t(0.01) * 600) * hardness
    s[:len(click)] += click * 2
    return s / np.max(np.abs(s))


def glass_ping(size=0.3):
    f0 = 2400 / (0.4 + size)
    s = _modal([f0, f0 * 2.32, f0 * 4.25], [3, 5, 9], [1, .5, .3], 1.6)
    return s / np.max(np.abs(s))


def glass_break(dur=0.9):
    s = np.zeros(int(SR * dur))
    for _ in range(60):
        i = int(_rng.uniform(0, 0.5) ** 2 * SR); g = glass_ping(_rng.uniform(0.02, 0.3))[: int(SR * 0.4)]
        e = min(len(s), i + len(g)); s[i:e] += g[: e - i] * _rng.uniform(0.1, 0.5) * np.exp(-i / SR * 4)
    s += _noise(dur, lo=3000) * np.exp(-_t(dur) * 9) * 0.6
    return s / np.max(np.abs(s))


def gear_tick(size=0.4):
    """One tooth engagement: very short metallic click."""
    s = _modal([3000 / (0.5 + size), 7100 / (0.5 + size)], [120, 200], [1, .5], 0.06)
    return s / np.max(np.abs(s))


def thud(mass=1.0):
    """Heavy impact on a surface: low body + short noise burst."""
    t = _t(0.5); f = 60 + 80 / (0.5 + mass)
    s = np.sin(2 * np.pi * f * t * (1 - 0.3 * t)) * np.exp(-t * 14) + _noise(0.5, hi=1200) * np.exp(-t * 40) * 0.8
    return s / np.max(np.abs(s))


def whoosh(dur=0.5):
    t = _t(dur); env = np.sin(np.pi * t / dur) ** 2
    lo = 300 + 1500 * t / dur
    s = _noise(dur, lo=200, hi=4000) * env
    return s / np.max(np.abs(s))


def roll(dur=1.0, speed=1.0):
    """Ball rolling on a rail: low rumble whose brightness follows speed (0..1)."""
    s = _noise(dur, lo=60, hi=600 + 2400 * speed) * 0.5
    return s / (np.max(np.abs(s)) + 1e-9)


def water(dur=1.0):
    s = np.zeros(int(SR * dur))
    for _ in range(int(40 * dur)):
        i = int(_rng.uniform(0, dur - 0.05) * SR); f = _rng.uniform(500, 1600); tt = _t(0.04)
        b = np.sin(2 * np.pi * f * tt * (1 + 3 * tt)) * np.exp(-tt * 90); s[i:i + len(b)] += b * _rng.uniform(.2, .6)
    s += _noise(dur, lo=400, hi=6000) * 0.25
    return s / np.max(np.abs(s))


KINDS = dict(metal_hit=metal_hit, glass_ping=glass_ping, glass_break=glass_break, gear_tick=gear_tick, thud=thud, whoosh=whoosh, water=water)


def track(dur, events, path="sfx.wav", beds=()):
    """events: [(t, kind, kwargs, gain)]; beds: [(t0, t1, 'roll', {'speed':..}, gain)] for continuous sounds."""
    buf = np.zeros(int(SR * dur) + SR)
    for t0, t1, kind, kw, g in beds:
        s = roll(t1 - t0, **kw) if kind == "roll" else KINDS[kind](t1 - t0, **kw)
        i = int(t0 * SR); buf[i:i + len(s)] += s * g
    for ev in events:
        t, kind, kw = ev[:3]; g = ev[3] if len(ev) > 3 else 0.5
        s = KINDS[kind](**kw); i = int(t * SR); e = min(len(buf), i + len(s)); buf[i:e] += s[: e - i] * g
    buf = buf[: int(SR * dur)]; buf /= max(1e-9, np.max(np.abs(buf))) / 0.8
    wavfile.write(path, SR, (buf * 32767).astype(np.int16))
    return path
