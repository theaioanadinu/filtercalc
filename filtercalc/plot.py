"""Diagrama Bode: raspunsul ideal vs. cel cu componente rotunjite."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import signal


def response(design, real=True, points=800):
    f = np.logspace(np.log10(design.fc / 100), np.log10(design.fc * 100), points)
    _, h = signal.freqs(*design.tf(real), worN=2 * np.pi * f)
    return f, 20 * np.log10(np.abs(h)), np.degrees(np.unwrap(np.angle(h)))


def bode(design, path=None):
    f, mag_i, ph_i = response(design, real=False)
    _, mag_r, ph_r = response(design, real=True)
    fig, (ax1, ax2) = plt.subplots(2, 1, sharex=True, figsize=(8, 6))
    ax1.semilogx(f, mag_i, label="ideal", color="#2563eb")
    ax1.semilogx(f, mag_r, "--", label=f"cu valori {design.series}", color="#dc2626")
    ax1.axhline(-3, color="gray", lw=0.8, ls=":")
    ax1.axvline(design.fc, color="gray", lw=0.8, ls=":")
    ax1.set_ylabel("Amplitudine [dB]")
    ax1.set_ylim(max(min(mag_i.min(), mag_r.min()), -100), 10)
    ax1.legend()
    ax1.grid(True, which="both", alpha=0.3)
    ax2.semilogx(f, ph_i, color="#2563eb")
    ax2.semilogx(f, ph_r, "--", color="#dc2626")
    ax2.set_ylabel("Faza [°]")
    ax2.set_xlabel("Frecventa [Hz]")
    ax2.grid(True, which="both", alpha=0.3)
    tip = "trece-jos" if design.ftype == "lowpass" else "trece-sus"
    fig.suptitle(f"{design.kind.capitalize()} {tip}, ordin {design.order}, fc = {design.fc:g} Hz")
    fig.tight_layout()
    if path:
        fig.savefig(path, dpi=130)
    return fig
