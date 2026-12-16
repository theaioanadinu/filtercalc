"""Prototipuri normalizate (fc = 1 rad/s) descompuse in sectiuni de ordin 1 si 2."""
from dataclasses import dataclass
import numpy as np
from scipy import signal


@dataclass
class Section:
    order: int       # 1 sau 2
    w0: float        # pulsatia proprie normalizata
    q: float = 0.5   # factorul de calitate (doar pentru ordin 2)


def prototype_poles(kind: str, order: int, ripple_db: float = 1.0) -> np.ndarray:
    kind = kind.lower()
    if kind == "butterworth":
        _, p, _ = signal.buttap(order)
    elif kind == "chebyshev":
        _, p, _ = signal.cheb1ap(order, ripple_db)
    elif kind == "bessel":
        _, p, _ = signal.besselap(order, norm="mag")   # -3 dB la w = 1
    else:
        raise ValueError(f"Tip necunoscut: {kind}")
    return p


def sections(kind: str, order: int, ripple_db: float = 1.0) -> list[Section]:
    """Grupeaza polii: fiecare pereche complex-conjugata -> sectiune de ordin 2,
    polul real (la ordin impar) -> sectiune de ordin 1. Sortate dupa Q crescator."""
    if not 1 <= order <= 10:
        raise ValueError("Ordinul trebuie sa fie intre 1 si 10")
    poles = prototype_poles(kind, order, ripple_db)
    out = []
    for p in poles:
        if abs(p.imag) < 1e-9:
            out.append(Section(1, abs(p.real)))
        elif p.imag > 0:
            w0 = abs(p)
            out.append(Section(2, w0, w0 / (-2 * p.real)))
    return sorted(out, key=lambda s: (s.order, s.q))
