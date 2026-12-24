"""Bake original offline skirmish sounds. NumPy is needed only to regenerate the WAVs."""

import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1] / "assets/audio/combat"
RATE = 22050
# Duration, centre frequency of swept air, resonant modes.
CUES = {
    "short_sword": (0.21, 1750, (1760, 2833)),
    "claymore": (0.35, 830, (735, 1435, 2600)),
    "axe": (0.29, 580, (209, 431)),
    "mace": (0.32, 340, (136, 320, 512)),
    "spear": (0.22, 2260, (440, 619)),
    "bow": (0.32, 0, (132, 265, 395, 539, 788, 1360)),
    "clash": (0.55, 0, (821, 1780, 2630, 3470, 5210)),
    "iron": (0.41, 0, (181, 402, 794, 1320, 2675)),
    "wood": (0.26, 0, (128, 216, 486, 885)),
    "plate": (0.28, 0, (354, 630, 1120, 2150, 3217)),
    "mail": (0.32, 0, (1620, 2450, 3325, 5210)),
    "break": (0.39, 0, (146, 274, 634, 1423)),
    "flesh": (0.20, 0, (88, 126, 190)),
    "arrow": (0.23, 0, (190, 476, 901)),
    "step": (0.21, 0, (92, 161)),
    "pain": (0.36, 0, ()),
    "death": (1.04, 0, ()),
}


def bake(name: str, variant: int) -> np.ndarray:
    duration, air, modes = CUES[name]
    rng = np.random.default_rng(1107 * sum(map(ord, name)) + variant)
    pitch = (0.84, 0.97, 1.07, 1.18)[variant]
    t = np.arange(round(RATE * duration * rng.uniform(0.91, 1.09))) / RATE
    u = t / t[-1]
    noise = rng.normal(size=t.size)
    low = np.convolve(noise, np.ones(14) / 4, mode="same")
    tau = 2 * np.pi
    if not modes:
        # Rough voiced source with changing pitch and open-to-closed vowel resonances.
        dying = name == "death"
        f0 = pitch * np.interp(
            u,
            [0, 0.12, 0.35, 0.8, 1],
            [154, 323, 278, 122, 82] if dying else [97, 172, 134, 84, 68],
        )
        f0 *= 1 + 0.041 * np.sin(39 * t) + 0.038 * low
        phase = tau * np.cumsum(f0) / RATE
        signal = 0.12 * low + 0.05 * noise
        for harmonic in range(1, 27):
            freq = f0 * harmonic
            gain = sum(
                a * np.exp(-(((freq - formant) / width) ** 2))
                for formant, width, a in [
                    (780 - 300 * u, 165, 1),
                    (1250 - 340 * u, 190, 0.69),
                    (2480, 290, 0.39),
                    (3400, 370, 0.19),
                ]
            )
            signal += gain * np.sin(phase * harmonic) / harmonic**0.6
        signal *= np.minimum(1, 15 * u) * (1 - u) ** 0.75 * (0.83 + 0.17 * np.sin(phase * 0.5))
        signal = np.tanh(1.8 * signal)
    elif air:
        sweep = air * pitch * (1.52 - u)
        carrier = np.sin(tau * np.cumsum(sweep) / RATE)
        breath = np.convolve(noise, np.hanning(45) / 6, mode="same")
        signal = (carrier * breath + 0.33 * low + 0.12 * noise) * np.sin(np.pi * u) ** 3
        for mode in modes:
            signal += 0.075 * np.sin(tau * mode * pitch * t) * np.sin(np.pi * u) ** 2
    else:
        signal = np.zeros_like(t)
        taps = {"mail": 9, "break": 6, "step": 2, "plate": 2, "clash": 2}.get(name, 1)
        for tap in range(taps):
            offset = 0 if not tap else rng.uniform(0.012, duration * (0.12 if taps == 2 else 0.65))
            x = np.maximum(0, t - offset)
            metallic = name in ("clash", "iron", "plate", "mail")
            decay = duration * (0.29 if metallic or name == "bow" else 0.14)
            burst = (0.5 * noise if metallic else 0.55 * low + 0.16 * noise) * np.exp(-x / 0.012)
            for i, mode in enumerate(modes):
                f = mode * pitch * rng.uniform(0.97, 1.03)
                burst += (
                    np.sin(tau * f * (x + 0.002 * (1 - np.exp(-100 * x))))
                    * np.exp(-x * (1 + i * 0.22) / decay)
                    / (1 + i * 0.33)
                )
            signal += (t >= offset) * burst / (1 + tap * 0.35)
        if name in ("step", "wood", "break", "flesh", "arrow"):
            signal += low * np.exp(-9 * u)
    signal *= np.minimum(1, 28 * (1 - u)) * np.minimum(1, 3000 * t)
    return np.round(signal * (23500 / np.max(np.abs(signal)))).astype("<i2")


def soften(samples: np.ndarray, cue: str) -> np.ndarray:
    """Edit the existing bank: soften boot transients and damp the vocal top end."""
    if cue not in ("step", "pain", "death"):
        return samples
    x = samples.astype(float)
    if cue == "step":
        # Separate heel and sole without adding equipment noise.
        sole = np.interp(np.arange(len(x)) * 1.28, np.arange(len(x)), x, right=0)
        delay = int(0.065 * RATE)
        x[delay:] += 0.42 * sole[:-delay]
        cutoff, attack = 2450, 0.006
    else:
        # Lower register and taper the sustained tail before low-pass filtering.
        speed = 0.88 if cue == "pain" else 0.83
        x = np.interp(np.arange(0, len(x), speed), np.arange(len(x)), x)
        x = x[: int(RATE * (0.32 if cue == "pain" else 0.74))]
        cutoff, attack = (940 if cue == "pain" else 1130), 0.014
    k = np.arange(-64, 65)
    fir = np.sinc(2 * cutoff * k / RATE) * np.hanning(len(k))
    x = np.convolve(x, fir / fir.sum(), mode="same")
    t = np.arange(len(x)) / RATE
    x *= np.minimum(1, t / attack) * np.minimum(1, t[::-1] / (t[-1] * 0.26))
    return np.round(x * (20500 / np.max(np.abs(x)))).astype("<i2")


if __name__ == "__main__":
    ROOT.mkdir(exist_ok=True)
    for cue in CUES:
        for i in range(4):
            with wave.open(str(ROOT / f"{cue}_{i}.wav"), "wb") as out:
                out.setparams((1, 2, RATE, 0, "NONE", ""))
                out.writeframes(soften(bake(cue, i), cue).tobytes())
