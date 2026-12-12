import pytest

from calculator import (
    AIRPORTS,
    fuel_required_lb,
    great_circle_nm,
    nm_to_km,
    number_of_legs,
    plan_flight,
    time_enroute_hours,
    validate_airport,
)


def test_jfk_to_lax_distance():
    d = great_circle_nm(*AIRPORTS["KJFK"], *AIRPORTS["KLAX"])
    assert d == pytest.approx(2146, abs=5)


def test_same_point_is_zero():
    assert great_circle_nm(40.0, -73.0, 40.0, -73.0) == pytest.approx(0.0)


def test_nm_to_km():
    assert nm_to_km(100) == pytest.approx(185.2)


def test_time_enroute():
    assert time_enroute_hours(900, 450) == pytest.approx(2.0)


def test_fuel_includes_45_minute_reserve():
    # 2.0 h en route + 0.75 h reserve = 2.75 h at 1000 lb/hr
    assert fuel_required_lb(900, 450, 1000) == pytest.approx(2750.0)


def test_legs_exact_multiple():
    assert number_of_legs(1000, 500) == 2


def test_legs_non_multiple():
    assert number_of_legs(1001, 500) == 3


def test_legs_short_trip():
    assert number_of_legs(100, 500) == 1


def test_lowercase_airport_accepted():
    assert validate_airport("  kjfk ") == "KJFK"


def test_plan_flight_lowercase():
    plan = plan_flight("kjfk", "klax", 450, 1000)
    assert plan["distance_nm"] == pytest.approx(2146, abs=5)
    assert plan["distance_km"] == pytest.approx(plan["distance_nm"] * 1.852)
    assert plan["hours"] == pytest.approx(plan["distance_nm"] / 450)
    assert plan["fuel_lb"] == pytest.approx(1000 * (plan["hours"] + 0.75))


def test_unknown_airport_raises():
    with pytest.raises(ValueError):
        validate_airport("XXXX")


def test_non_text_airport_raises():
    with pytest.raises(ValueError):
        validate_airport(123)


@pytest.mark.parametrize("speed", [0,-0.5,-100])
def test_bad_speed_raises(speed):
    with pytest.raises(ValueError):
        time_enroute_hours(900, speed)


@pytest.mark.parametrize("burn", [0, -50])
def test_bad_burn_raises(burn):
    with pytest.raises(ValueError):
        fuel_required_lb(900, 450, burn)


@pytest.mark.parametrize("max_leg", [0, -10])
def test_bad_max_leg_raises(max_leg):
    with pytest.raises(ValueError):
        number_of_legs(1000, max_leg)
