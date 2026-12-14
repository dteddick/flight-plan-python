# flight-plan-python

[![CI](https://github.com/dteddick/flight-plan-python/actions/workflows/ci.yml/badge.svg)](https://github.com/dteddick/flight-plan-python/actions/workflows/ci.yml)

A small flight-plan calculator in Python, built as practice for testing code written with Artificial Intelligence (AI) help. It is built with Claude Code, and guardrails keep that work in check: a `CLAUDE.md` file of rules and a hook that runs the tests after every file edit.

## What it does

Given two airports, a ground speed and a fuel burn rate, `plan_flight` returns:

- the distance in nautical miles (NM) and in kilometers
- the time en route in hours
- the fuel needed in pounds, including a 45-minute reserve

It also converts NM to kilometers, counts the legs of a trip for a maximum leg length, and rejects bad input (unknown airport codes, zero or negative speed, fuel burn or leg length) with a clear error. Five airports are built in: KJFK, KLAX, KORD, KDEN and KATL. It uses only the Python standard library.

```python
from calculator import plan_flight

plan_flight("KJFK", "KLAX", 450, 1000)  # airports, speed in knots, burn in lb per hour
```

## Run it (Mac)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
```

## What the tests cover

`test_calculator.py` has 24 tests that check:

- distances against published figures for all five airports, plus a half-the-equator check
- unit conversion, time en route, and fuel with the 45-minute reserve
- leg counts, including exact multiples and short trips
- airport codes typed in lowercase or with extra spaces
- errors for unknown airports and for zero or negative speed, fuel burn and leg length

## Checking that the tests catch real bugs

Passing tests only help if they would fail when the code is wrong. `mutation_tests.py` checks this. It makes 17 deliberately planted bugs, one at a time, in a temporary copy of `calculator.py`, such as a wrong Earth radius, a swapped formula term or a changed limit. It then runs the tests against each copy, and every planted bug must make at least one test fail. Run it with:

```bash
python mutation_tests.py
```

The script reports how many planted bugs the tests caught, and exits with an error if any were missed. Currently all 17 are caught. The project's own files are never changed.

## Continuous Integration (CI)

GitHub Actions runs `.github/workflows/ci.yml` on every push and every pull request. It installs the requirements, runs the test suite, then runs the planted-bug check. The run fails if a test fails or a planted bug goes unnoticed.

## Guardrails for AI-assisted work

- `CLAUDE.md` holds the rules Claude Code follows: never change a test's expected value, delete a test or skip a test without asking and giving evidence; state the file, line and reason before editing code; make one change at a time and rerun the full suite; leave all git commands to the developer.
- `.claude/settings.json` sets a hook that runs the test suite after every file edit Claude Code makes. A failing run is sent back to Claude Code to fix.

## How changes are made

Each change is tracked as a Jira ticket (for example FLIGHT-2 or FLIGHT-4). The work happens on a branch named for the ticket, is committed with the ticket number in the message, and is merged through a GitHub pull request. The commit history shows this flow.
