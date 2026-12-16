import numpy as np
import pytest
from filtercalc import design_filter
from filtercalc.plot import response


def gain_at(d, f, real=False):
    fr, mag, _ = response(d, real=real, points=4000)
    return np.interp(np.log10(f), np.log10(fr), mag)


@pytest.mark.parametrize("ftype", ["lowpass", "highpass"])
@pytest.mark.parametrize("kind", ["butterworth", "bessel"])
@pytest.mark.parametrize("order", [1, 2, 3, 4, 5, 6])
def test_minus_3db_at_fc(kind, ftype, order):
    d = design_filter(kind, ftype, order, fc=1000)
    assert gain_at(d, 1000) == pytest.approx(-3.01, abs=0.05)


@pytest.mark.parametrize("order", [2, 4, 6])
def test_butterworth_rolloff(order):
    d = design_filter("butterworth", "lowpass", order, fc=1000)
    # o decada peste fc: aprox. -20*n dB
    assert gain_at(d, 10_000) == pytest.approx(-20 * order, abs=0.5)


def test_number_of_stages():
    assert len(design_filter(order=5).stages) == 3   # 2 + 2 + 1


def test_rounded_values_close_to_ideal():
    d = design_filter("butterworth", "lowpass", 4, fc=1000, series="E24")
    assert abs(gain_at(d, 1000, real=True) - gain_at(d, 1000)) < 0.5


def test_bad_input():
    with pytest.raises(ValueError):
        design_filter(kind="eliptic")
    with pytest.raises(ValueError):
        design_filter(fc=-5)
