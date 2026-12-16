# filtercalc

![tests](https://github.com/theaioanadinu/filtercalc/actions/workflows/tests.yml/badge.svg)

Calculator de **filtre active Sallen-Key** (trece-jos și trece-sus) de tip **Butterworth, Chebyshev sau Bessel**.
Alegi tipul, ordinul și frecvența de tăiere, iar programul:

1. descompune prototipul în etaje de ordin 2 (și un etaj de ordin 1 la ordin impar);
2. calculează valorile R și C pentru fiecare etaj;
3. le rotunjește la seriile standard **E12 / E24**;
4. recalculează f0 și Q cu valorile rotunjite și arată eroarea;
5. desenează diagrama Bode: **ideal vs. cu componente reale**.

![Bode](docs/bode_demo.png)

## Instalare

```bash
git clone https://github.com/theaioanadinu/filtercalc.git
cd filtercalc
pip install -e ".[dev]"
```

## Utilizare

```bash
filtercalc --kind butterworth --type lowpass --order 4 --fc 1000 --series E24 --plot bode.png
```

```
Etaj 1 (ordin 2): f0 = 1000.0 Hz (real 1030.6, +3.1%), Q = 0.541 (real 0.530)
    R1  = 9.1 kΩ
    R2  = 9.1 kΩ
    C1  = 18 nF
    C2  = 16 nF
...
Atenuare la fc cu valorile rotunjite: -3.06 dB
```

Din Python:

```python
from filtercalc import design_filter
d = design_filter("bessel", "highpass", order=3, fc=2000, series="E12")
for st in d.stages:
    print(st.order, st.f0_real, st.parts)
```

## Teoria pe scurt

Etaj trece-jos Sallen-Key, amplificare unitară, cu R1 = R2 = R:

$$\omega_0 = \frac{1}{R\sqrt{C_1 C_2}}, \qquad Q = \frac{1}{2}\sqrt{\frac{C_1}{C_2}}$$

Etaj trece-sus cu C1 = C2 = C:

$$\omega_0 = \frac{1}{C\sqrt{R_f R_g}}, \qquad Q = \frac{1}{2}\sqrt{\frac{R_g}{R_f}}$$

Polii prototipului normalizat vin din `scipy.signal` (`buttap`, `cheb1ap`, `besselap`). Fiecare pereche complex-conjugată $p$ devine un etaj cu
$\omega_0 = |p|$ și $Q = |p| / (-2\,\mathrm{Re}\,p)$. Pentru trece-sus se aplică transformarea $s \to \omega_c/s$.

> Notă: la Chebyshev, `fc` este marginea benzii de riplu, nu punctul de −3 dB.

## Teste

```bash
pytest -q
```

Testele verifică, printre altele, că filtrele Butterworth/Bessel au −3 dB la fc pentru ordinele 1–6 și că panta este −20·n dB/decadă.

## Planuri

- [ ] interfață web (Streamlit)
- [ ] optimizarea alegerii condensatorului pentru eroare minimă după rotunjire
- [ ] export netlist SPICE pentru verificare în LTspice / OrCAD
- [ ] filtre trece-bandă
