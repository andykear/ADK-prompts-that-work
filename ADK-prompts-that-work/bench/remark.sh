#!/bin/bash
# re-mark a sample: keep first grade as .bench-grade-1.json, write second as .bench-grade.json then swap back
cd "$(dirname "$0")"
for d in "$@"; do
 ( cp $d/.bench-grade.json $d/.bench-grade-1.json
   python3 grade_report.py $d >/dev/null 2>&1
   mv $d/.bench-grade.json $d/.bench-grade-2.json
   cp $d/.bench-grade-1.json $d/.bench-grade.json ) &
done
wait
