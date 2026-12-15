import pytest
from app.services import calculations as c


def test_pct_change():
    assert c.pct_change(110, 100) == pytest.approx(10)
    assert c.pct_change(90, 100) == pytest.approx(-10)
    assert c.pct_change(5, 0) is None


def test_pnl_and_missing_position():
    assert c.pnl(120, 100, 3) == pytest.approx(60)
    assert c.pnl(120, None, None) is None


def test_alert_boundaries_are_inclusive():
    assert c.is_alert_hit("BELOW", 100, 100)
    assert c.is_alert_hit("ABOVE", 100, 100)
    assert not c.is_alert_hit("BELOW", 101, 100)
    assert not c.is_alert_hit("ABOVE", 99, 100)


def test_distance_pct():
    assert c.distance_pct(100, 110) == pytest.approx(10)
