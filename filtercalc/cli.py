"""Interfata in linia de comanda:  python -m filtercalc --kind bessel --order 3 --fc 2000"""
import argparse
from .design import design_filter
from .eseries import format_value
from .plot import bode, response


def main(argv=None):
    ap = argparse.ArgumentParser(description="Calculator de filtre active Sallen-Key")
    ap.add_argument("--kind", default="butterworth", choices=["butterworth", "chebyshev", "bessel"])
    ap.add_argument("--type", dest="ftype", default="lowpass", choices=["lowpass", "highpass"])
    ap.add_argument("--order", type=int, default=4)
    ap.add_argument("--fc", type=float, default=1000.0, help="frecventa de taiere [Hz]")
    ap.add_argument("--series", default="E24", choices=["E12", "E24"])
    ap.add_argument("--ripple", type=float, default=1.0, help="riplu Chebyshev [dB]")
    ap.add_argument("--plot", metavar="FISIER.png", help="salveaza diagrama Bode")
    a = ap.parse_args(argv)

    d = design_filter(a.kind, a.ftype, a.order, a.fc, a.series, a.ripple)
    print(f"\n{d.kind} {d.ftype}, ordin {d.order}, fc = {d.fc:g} Hz, serie {d.series}\n")
    for i, st in enumerate(d.stages, 1):
        err_f = 100 * (st.f0_real - st.f0) / st.f0
        print(f"Etaj {i} (ordin {st.order}): f0 = {st.f0:.1f} Hz (real {st.f0_real:.1f}, {err_f:+.1f}%)"
              + (f", Q = {st.q:.3f} (real {st.q_real:.3f})" if st.order == 2 else ""))
        for name, v in st.parts.items():
            print(f"    {name:3s} = {format_value(v, 'Ω' if name.startswith('R') else 'F')}")
    f, mag, _ = response(d, real=True)
    import numpy as np
    idx = np.argmin(abs(f - d.fc))
    print(f"\nAtenuare la fc cu valorile rotunjite: {mag[idx]:.2f} dB")
    if a.plot:
        bode(d, a.plot)
        print(f"Diagrama Bode salvata in {a.plot}")


if __name__ == "__main__":
    main()
