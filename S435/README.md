# City Public Art Installations - API Change Experiment

This workspace contains two projects demonstrating a baseline API and an enhanced, backward-compatible API including filtering, expansions, pagination, sorting, and predictive fields.

- Project_A_BaselineInstallations: Baseline simple API endpoint
- Project_B_EnhancedInstallations: Enhanced API with new features

Shared artifacts: test_data.json, run_all.sh, compare_report.md

Run the full suite:

- On Windows PowerShell: bash run_all.sh

Each project's `run_tests.sh` prepares a venv, installs requirements, runs pytest and the test runner, and writes results to `results/` and logs to `logs/`.
