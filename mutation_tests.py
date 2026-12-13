"""Hand-written mutation tests for calculator.py (standard library only).

Each mutant makes one small, deliberate change to a *copy* of calculator.py
in a temporary directory, then runs the real test suite against that copy.

  KILLED   - at least one test failed: the suite detects this bug.
  SURVIVED - every test still passed: the suite cannot see this bug.

The project's own calculator.py and test_calculator.py are never modified.

Run with:
    python mutation_tests.py            # all mutants
    python mutation_tests.py M03 M07    # selected mutants by id
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = "calculator.py"
TESTS = "test_calculator.py"

# (id, description, exact text to find in calculator.py, replacement)
# The text to find must occur exactly once, so every mutant is unambiguous.
MUTANTS = [
    ("M01", "Earth radius in statute miles instead of NM",
     "EARTH_RADIUS_NM = 3440.065", "EARTH_RADIUS_NM = 3958.8"),
    ("M02", "Earth radius slightly off (3440.065 -> 3440.0)",
     "EARTH_RADIUS_NM = 3440.065", "EARTH_RADIUS_NM = 3440.0"),
    ("M03", "km-per-NM uses statute-mile factor",
     "KM_PER_NM = 1.852", "KM_PER_NM = 1.609"),
    ("M04", "Haversine: drop the /2 on the longitude term",
     "math.sin(dlam / 2) ** 2", "math.sin(dlam) ** 2"),
    ("M05", "Haversine: cos(phi2) replaced by cos(phi1)",
     "math.cos(phi1) * math.cos(phi2)", "math.cos(phi1) * math.cos(phi1)"),
    ("M06", "Ground-speed guard: <= 0 becomes < 0",
     "if ground_speed_kt <= 0:", "if ground_speed_kt < 0:"),
    ("M07", "Fuel-burn guard: <= 0 becomes < 0",
     "if burn_lb_per_hr <= 0:", "if burn_lb_per_hr < 0:"),
    ("M08", "Max-leg guard: <= 0 becomes < 0",
     "if max_leg_nm <= 0:", "if max_leg_nm < 0:"),
    ("M09", "Default reserve 45 min becomes 30 min",
     "reserve_minutes=45):", "reserve_minutes=30):"),
    ("M10", "Reserve minutes divided by 100 instead of 60",
     "reserve_minutes / 60", "reserve_minutes / 100"),
    ("M11", "Leg count uses floor instead of ceil",
     "math.ceil(distance_nm / max_leg_nm)", "math.floor(distance_nm / max_leg_nm)"),
    ("M12", "Leg count is int(d/m) + 1 (off by one on exact multiples)",
     "math.ceil(distance_nm / max_leg_nm)", "int(distance_nm / max_leg_nm) + 1"),
    ("M13", "Airport code not stripped of whitespace",
     "clean = code.strip().upper()", "clean = code.upper()"),
    ("M14", "plan_flight validates origin twice (dest ignored)",
     "dest = validate_airport(dest)", "dest = validate_airport(origin)"),
    ("M15", "plan_flight reports distance_km as NM",
     '"distance_km": nm_to_km(distance_nm),', '"distance_km": distance_nm,'),
    ("M16", "KDEN latitude wrong by 10°",
     '"KDEN": (39.8561, -104.6737),', '"KDEN": (29.8561, -104.6737),'),
    ("M17", "Unknown-airport check removed (KeyError instead of ValueError)",
     "    if clean not in AIRPORTS:\n", "    if False:\n"),
]


def run_suite(workdir):
    """Run pytest in workdir; return (exit_code, last line of output)."""
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", TESTS],
        cwd=workdir, capture_output=True, text=True,
    )
    lines = [l for l in proc.stdout.strip().splitlines() if l.strip()]
    return proc.returncode, (lines[-1] if lines else proc.stderr.strip()[-200:])


def make_workdir(tmp, name, source_text):
    workdir = Path(tmp) / name
    workdir.mkdir()
    (workdir / SOURCE).write_text(source_text)
    shutil.copy(ROOT / TESTS, workdir / TESTS)
    return workdir


def main(selected):
    original = (ROOT / SOURCE).read_text()
    mutants = [m for m in MUTANTS if not selected or m[0] in selected]
    unknown = selected - {m[0] for m in MUTANTS}
    if unknown:
        print(f"Unknown mutant id(s): {', '.join(sorted(unknown))}. "
              f"Valid ids: {MUTANTS[0][0]}-{MUTANTS[-1][0]}.")
        return 2

    with tempfile.TemporaryDirectory() as tmp:
        # Sanity check: the unmutated copy must pass, or results mean nothing.
        code, summary = run_suite(make_workdir(tmp, "baseline", original))
        if code != 0:
            print(f"Baseline suite does not pass ({summary}); aborting.")
            return 2
        print(f"Baseline: {summary}\n")

        killed, survived = [], []
        for mid, desc, old, new in mutants:
            count = original.count(old)
            if count != 1:
                print(f"{mid}  INVALID   text found {count} times: {old!r}")
                return 2
            code, summary = run_suite(
                make_workdir(tmp, mid, original.replace(old, new, 1)))
            # pytest exit 1 = tests failed; 2-4 = error/usage, also a detection.
            status = "KILLED" if code != 0 else "SURVIVED"
            (killed if code != 0 else survived).append(mid)
            print(f"{mid}  {status:<8}  {desc}\n      -> {summary}")

    total = len(killed) + len(survived)
    print(f"\nMutation score: {len(killed)}/{total} killed "
          f"({100 * len(killed) / total:.0f}%)")
    if survived:
        print("Survivors (gaps in the test suite): " + ", ".join(survived))
    return 0 if not survived else 1


if __name__ == "__main__":
    sys.exit(main(set(sys.argv[1:])))
