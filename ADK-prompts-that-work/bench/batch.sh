#!/bin/bash
# batch.sh <queue file> <parallel>   queue lines: exp variant n promptfile model [project]
B="$(cd "$(dirname "$0")" && pwd)"
cd "$B"
xargs -P "${2:-4}" -L 1 ./${RUNNER:-run.sh} < "$1"
