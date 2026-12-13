# Project: flight-plan-python
 
## Rules
- Use the virtual environment in .venv. Run tests with:
  python -m pytest -q
- Never change a test's expected value or tolerance, delete a test,
  or add skip/xfail markers without asking me first and giving
  independent evidence that the test is wrong.
- Before editing code, state the file, the line, and the reason.
  Make one change at a time and rerun the full suite.
- Never run git commit, push, reset, restore, or checkout. I do git.
- When reporting results, paste the raw pytest summary line.
- If a failure looks like an install or setup problem, stop and say so.
 
## Domain facts
- Distances are nautical miles (NM). 1 NM = 1.852 km exactly.
- Fuel reserve is 45 minutes unless stated otherwise.