#!/usr/bin/env bash
set -e
ROOT=$(pwd)
RESULTS_DIR=$ROOT/results
mkdir -p $RESULTS_DIR

# Run Project A
pushd Project_A_BaselineInstallations
bash run_tests.sh
cp results/results_pre.json ../results/results_pre.json
cp logs/log_pre.txt ../results/log_pre.txt
popd

# Run Project B
pushd Project_B_EnhancedInstallations
bash run_tests.sh
cp results/results_post.json ../results/results_post.json
cp logs/log_post.txt ../results/log_post.txt
popd

# Generate compare report
python - << 'PY'
import json
from pathlib import Path
r=Path('results')
pre=json.load(open(r/'results_pre.json'))
post=json.load(open(r/'results_post.json'))
report=[]
report.append('# Compare Report')
report.append('')
report.append('## Summary')
report.append(f"Pre: {pre['summary']}\nPost: {post['summary']}")
report.append('\n## Per test comparison')
for pre_r, post_r in zip(pre['results'], post['results']):
    ok_pre = pre_r['ok']
    ok_post = post_r['ok']
    report.append(f"- {pre_r['id']}: pre={ok_pre}, post={ok_post}")
    if pre_r['ok'] != post_r['ok']:
        report.append(f"  - Notes: pre details={pre_r.get('details')}, post details={post_r.get('details')}")

# Differences in response shapes (fields added)
report.append('\n## Response shape differences sample')
try:
    sample_pre = pre['results']
    sample_post = post['results']
    # just print summary; details are in logs
    report.append('See logs/log_pre.txt and logs/log_post.txt for details')
except Exception:
    report.append('Unable to collect shape samples')

open('compare_report.md','w').write('\n'.join(report))
print('Report generated')
PY

echo "All done. Reports and results are in $RESULTS_DIR and compare_report.md"
