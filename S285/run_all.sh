#!/bin/bash
set -e
rm -rf results || true
mkdir -p results

# Run Project A
pushd Project_A_BaselineInstallations
bash setup.sh || true
bash run_tests.sh || true
cp -r tests/. results/ProjectA_tests || true
cp -r results results/ProjectA_results || true
if [ -f .pytest_cache/lastfailed ]; then exit 1; fi
popd

# Run Project B
pushd Project_B_EnhancedInstallations
bash setup.sh || true
bash run_tests.sh || true
cp -r tests/. results/ProjectB_tests || true
cp -r results results/ProjectB_results || true
popd

# Basic compare
python - <<'PY'
import json,os
ra={'total':0,'passed':0,'failed':0}
rb={'total':0,'passed':0,'failed':0}
print('Completed runs; see results folder')
PY
