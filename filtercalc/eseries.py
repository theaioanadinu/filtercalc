"""Seriile de valori standard E12 si E24 (IEC 60063) si rotunjirea la ele."""
import math

E12 = [1.0, 1.2, 1.5, 1.8, 2.2, 2.7, 3.3, 3.9, 4.7, 5.6, 6.8, 8.2]
E24 = [1.0, 1.1, 1.2, 1.3, 1.5, 1.6, 1.8, 2.0, 2.2, 2.4, 2.7, 3.0,
       3.3, 3.6, 3.9, 4.3, 4.7, 5.1, 5.6, 6.2, 6.8, 7.5, 8.2, 9.1]

SERIES = {"E12": E12, "E24": E24}


def round_to_series(value: float, series: str = "E24") -> float:
    """Rotunjeste `value` la cea mai apropiata valoare din serie (pe scara logaritmica)."""
    if value <= 0:
        raise ValueError("Valoarea trebuie sa fie pozitiva")
    base = SERIES[series]
    decade = math.floor(math.log10(value))
    candidates = [m * 10 ** d for d in (decade - 1, decade, decade + 1) for m in base]
    return min(candidates, key=lambda c: abs(math.log(c / value)))


def format_value(value: float, unit: str) -> str:
    """Formateaza cu prefix SI: 4700 -> '4.7 kΩ', 1e-8 -> '10 nF'."""
    prefixes = [(1e6, "M"), (1e3, "k"), (1, ""), (1e-3, "m"),
                (1e-6, "µ"), (1e-9, "n"), (1e-12, "p")]
    for factor, p in prefixes:
        if value >= factor * 0.9999:
            return f"{value / factor:.3g} {p}{unit}"
    return f"{value:.3g} {unit}"
