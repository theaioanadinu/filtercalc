import pytest
from filtercalc.eseries import round_to_series, format_value


@pytest.mark.parametrize("val,series,exp", [
    (4650, "E12", 4700), (1.05e-8, "E12", 1e-8), (9.6e3, "E24", 10e3),
    (1234, "E24", 1200), (0.98, "E12", 1.0),
])
def test_round(val, series, exp):
    assert round_to_series(val, series) == pytest.approx(exp)


def test_negative():
    with pytest.raises(ValueError):
        round_to_series(-1)


def test_format():
    assert format_value(4700, "Ω") == "4.7 kΩ"
    assert format_value(1e-8, "F") == "10 nF"
