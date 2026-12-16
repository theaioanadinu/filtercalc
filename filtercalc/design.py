"""Proiectarea etajelor Sallen-Key cu amplificare unitara si componente standard.

Trece-jos, ordin 2 (R1 = R2 = R):
    C1 (reactie, spre iesire) / C2 (spre masa) = 4 Q^2,   w0 = 1 / (R * sqrt(C1*C2))
Trece-sus, ordin 2 (C1 = C2 = C):
    Rg (spre masa) / Rf (reactie) = 4 Q^2,                w0 = 1 / (C * sqrt(Rg*Rf))
Ordin 1: celula RC urmata de repetor, w0 = 1 / (R*C).
"""
from dataclasses import dataclass, field
import math
import numpy as np

from .eseries import round_to_series
from .prototypes import sections


@dataclass
class Stage:
    order: int
    f0: float                 # frecventa proprie tinta [Hz]
    q: float                  # Q tinta
    parts: dict = field(default_factory=dict)   # nume -> valoare rotunjita
    f0_real: float = 0.0      # cu valorile rotunjite
    q_real: float = 0.0

    def tf(self, ftype: str, real: bool = True):
        """Functia de transfer (num, den) in s pentru etaj."""
        w0 = 2 * math.pi * (self.f0_real if real else self.f0)
        q = self.q_real if real else self.q
        if self.order == 1:
            den = [1 / w0, 1]
            num = [1] if ftype == "lowpass" else [1 / w0, 0]
        else:
            den = [1 / w0**2, 1 / (w0 * q), 1]
            num = [1] if ftype == "lowpass" else [1 / w0**2, 0, 0]
        return np.array(num, float), np.array(den, float)


@dataclass
class FilterDesign:
    kind: str
    ftype: str
    order: int
    fc: float
    series: str
    stages: list

    def tf(self, real: bool = True):
        num, den = np.array([1.0]), np.array([1.0])
        for st in self.stages:
            n, d = st.tf(self.ftype, real)
            num, den = np.polymul(num, n), np.polymul(den, d)
        return num, den


def _design_stage(order, w0, q, ftype, series, c_base):
    """Alege componentele unui etaj si recalculeaza f0/Q cu valorile rotunjite."""
    r = lambda v: round_to_series(v, series)
    if order == 1:
        C = r(c_base)
        R = r(1 / (w0 * C))
        parts = {"R": R, "C": C}
        return parts, 1 / (2 * math.pi * R * C), 0.5

    if ftype == "lowpass":
        C2 = r(c_base)
        C1 = r(4 * q**2 * C2)
        R = r(1 / (w0 * math.sqrt(C1 * C2)))
        parts = {"R1": R, "R2": R, "C1": C1, "C2": C2}
        w = 1 / (R * math.sqrt(C1 * C2))
        q_real = 0.5 * math.sqrt(C1 / C2)
    else:
        C = r(c_base)
        # Rf * Rg = 1/(w0 C)^2 si Rg/Rf = 4Q^2
        Rf = r(1 / (w0 * C * 2 * q))
        Rg = r(4 * q**2 * Rf)
        parts = {"C1": C, "C2": C, "Rf": Rf, "Rg": Rg}
        w = 1 / (C * math.sqrt(Rf * Rg))
        q_real = 0.5 * math.sqrt(Rg / Rf)
    return parts, w / (2 * math.pi), q_real


def design_filter(kind="butterworth", ftype="lowpass", order=4, fc=1000.0,
                  series="E24", ripple_db=1.0, c_base=None) -> FilterDesign:
    """Proiecteaza filtrul complet.

    c_base: condensatorul de pornire; implicit ales astfel incat rezistentele
    sa iasa in jurul a 10 kΩ (zona comoda pentru AO uzuale).
    """
    if ftype not in ("lowpass", "highpass"):
        raise ValueError("ftype trebuie sa fie 'lowpass' sau 'highpass'")
    if fc <= 0:
        raise ValueError("fc trebuie sa fie pozitiva")
    wc = 2 * math.pi * fc
    if c_base is None:
        c_base = 1 / (wc * 10e3)

    stages = []
    for s in sections(kind, order, ripple_db):
        # trece-sus: transformarea s -> wc/s inverseaza pulsatia proprie, Q ramane
        w0 = wc * s.w0 if ftype == "lowpass" else wc / s.w0
        parts, f_real, q_real = _design_stage(s.order, w0, s.q, ftype, series, c_base)
        stages.append(Stage(s.order, w0 / (2 * math.pi), s.q, parts, f_real, q_real))
    return FilterDesign(kind, ftype, order, fc, series, stages)
