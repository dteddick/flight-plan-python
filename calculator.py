"""Flight-plan calculator (standard library only)."""

import logging
import math
import os

logger = logging.getLogger(__name__)

# Debug logs are written only when DEBUG=1; otherwise this logger is silent.
# The log file is DEBUG_LOG if set, else debug.log in the current directory.
if os.environ.get("DEBUG") == "1":
    if not any(isinstance(h, logging.FileHandler) for h in logger.handlers):
        _log_path = os.environ.get("DEBUG_LOG") or "debug.log"
        _log_dir = os.path.dirname(_log_path)
        if _log_dir:
            os.makedirs(_log_dir, exist_ok=True)
        _handler = logging.FileHandler(_log_path)
        _handler.setFormatter(
            logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
        )
        logger.addHandler(_handler)
    logger.setLevel(logging.DEBUG)
else:
    logger.addHandler(logging.NullHandler())
    logger.propagate = False

EARTH_RADIUS_NM = 3440.065
KM_PER_NM = 1.852

AIRPORTS = {
    "KJFK": (40.6413, -73.7781),
    "KLAX": (33.9416, -118.4085),
    "KORD": (41.9742, -87.9073),
    "KDEN": (39.8561, -104.6737),
    "KATL": (33.6407, -84.4277),
}


def validate_airport(code):
    """Return a cleaned ICAO code, or raise ValueError if it is unknown."""
    if not isinstance(code, str):
        message = f"Airport code must be text, got {type(code).__name__}"
        logger.debug("validate_airport(code=%r) raised ValueError: %s", code, message)
        raise ValueError(message)
    clean = code.strip().upper()
    if clean not in AIRPORTS:
        message = f"Unknown airport code: {code!r}"
        logger.debug("validate_airport(code=%r) raised ValueError: %s", code, message)
        raise ValueError(message)
    logger.debug("validate_airport(code=%r) -> %r", code, clean)
    return clean


def great_circle_nm(lat1, lon1, lat2, lon2):
    """Haversine distance between two points, in nautical miles."""
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2) ** 2
    result = 2 * EARTH_RADIUS_NM * math.asin(math.sqrt(a))
    logger.debug(
        "great_circle_nm(lat1=%r, lon1=%r, lat2=%r, lon2=%r) -> %r",
        lat1, lon1, lat2, lon2, result,
    )
    return result


def nm_to_km(nm):
    result = nm * KM_PER_NM
    logger.debug("nm_to_km(nm=%r) -> %r", nm, result)
    return result


def time_enroute_hours(distance_nm, ground_speed_kt):
    if ground_speed_kt <= 0:
        message = "Ground speed must be greater than 0"
        logger.debug(
            "time_enroute_hours(distance_nm=%r, ground_speed_kt=%r) raised ValueError: %s",
            distance_nm, ground_speed_kt, message,
        )
        raise ValueError(message)
    result = distance_nm / ground_speed_kt
    logger.debug(
        "time_enroute_hours(distance_nm=%r, ground_speed_kt=%r) -> %r",
        distance_nm, ground_speed_kt, result,
    )
    return result


def fuel_required_lb(distance_nm, ground_speed_kt, burn_lb_per_hr, reserve_minutes=45):
    try:
        if burn_lb_per_hr <= 0:
            raise ValueError("Fuel burn must be greater than 0")
        hours = time_enroute_hours(distance_nm, ground_speed_kt)
    except ValueError as exc:
        logger.debug(
            "fuel_required_lb(distance_nm=%r, ground_speed_kt=%r, burn_lb_per_hr=%r, "
            "reserve_minutes=%r) raised ValueError: %s",
            distance_nm, ground_speed_kt, burn_lb_per_hr, reserve_minutes, exc,
        )
        raise
    result = burn_lb_per_hr * (hours + reserve_minutes / 60)
    logger.debug(
        "fuel_required_lb(distance_nm=%r, ground_speed_kt=%r, burn_lb_per_hr=%r, "
        "reserve_minutes=%r) -> %r",
        distance_nm, ground_speed_kt, burn_lb_per_hr, reserve_minutes, result,
    )
    return result


def number_of_legs(distance_nm, max_leg_nm):
    if max_leg_nm <= 0:
        message = "Maximum leg length must be greater than 0"
        logger.debug(
            "number_of_legs(distance_nm=%r, max_leg_nm=%r) raised ValueError: %s",
            distance_nm, max_leg_nm, message,
        )
        raise ValueError(message)
    result = math.ceil(distance_nm / max_leg_nm)
    logger.debug(
        "number_of_legs(distance_nm=%r, max_leg_nm=%r) -> %r",
        distance_nm, max_leg_nm, result,
    )
    return result


def plan_flight(origin, dest, ground_speed_kt, burn_lb_per_hr):
    raw_origin, raw_dest = origin, dest
    try:
        origin = validate_airport(origin)
        dest = validate_airport(dest)
        lat1, lon1 = AIRPORTS[origin]
        lat2, lon2 = AIRPORTS[dest]
        distance_nm = great_circle_nm(lat1, lon1, lat2, lon2)
        result = {
            "distance_nm": distance_nm,
            "distance_km": nm_to_km(distance_nm),
            "hours": time_enroute_hours(distance_nm, ground_speed_kt),
            "fuel_lb": fuel_required_lb(distance_nm, ground_speed_kt, burn_lb_per_hr),
        }
    except ValueError as exc:
        logger.debug(
            "plan_flight(origin=%r, dest=%r, ground_speed_kt=%r, burn_lb_per_hr=%r) "
            "raised ValueError: %s",
            raw_origin, raw_dest, ground_speed_kt, burn_lb_per_hr, exc,
        )
        raise
    logger.debug(
        "plan_flight(origin=%r, dest=%r, ground_speed_kt=%r, burn_lb_per_hr=%r) -> %r",
        raw_origin, raw_dest, ground_speed_kt, burn_lb_per_hr, result,
    )
    return result
