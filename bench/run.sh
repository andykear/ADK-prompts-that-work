#!/bin/bash
# run.sh <exp> <variant> <n> <promptfile> [model] [project]
#   One fresh, headless Claude Code run on a fresh copy of a test project. Results go to runs/<exp>/<variant>-<model>[-<effort>]-<n>/.
#   Environment: ADK_PLUGIN_DIR (required) = your installed ADK Claude Code plugin folder; EFFORT (optional, e.g. medium); BUDGET (USD cap, default 6).
B="$(cd "$(dirname "$0")" && pwd)"
EXP=$1; VAR=$2; N=$3; PF=$4; MODEL=${5:-sonnet}; PROJ=${6:-$B/projects/harbour}
: "${ADK_PLUGIN_DIR:?set ADK_PLUGIN_DIR to your ADK Claude Code plugin folder}"
R="$B/runs/$EXP/$VAR-$MODEL${EFFORT:+-$EFFORT}-$N"
rm -rf "$R"; mkdir -p "$R"
cp -R "$PROJ/." "$R/"; rm -f "$R"/.bench-*
case "$PROJ" in *breakwater*) cp "$B/test-files/Breakwater.fmp12" "$R/";; *quayside*) cp "$B/test-files/Quayside.fmp12" "$R/";; *lakeside*) cp "$B/test-files/Lakeside.fmp12" "$R/";; *) cp "$B/test-files/Harbour.fmp12" "$R/";; esac
cp "$PF" "$R/.bench-prompt.txt"
cd "$R"
export BENCH_RUN_DIR="$R" PATH="$B/guard:$PATH" FMADK_PLUGINS=off ADK_NO_TELEMETRY=1 FMADK_NO_ANALYTICS=1
start=$(date +%s)
claude -p "$(cat .bench-prompt.txt)" --model "$MODEL" ${EFFORT:+--effort $EFFORT} --setting-sources project --plugin-dir "$ADK_PLUGIN_DIR" \
  --strict-mcp-config --mcp-config '{"mcpServers":{}}' --permission-mode bypassPermissions \
  --output-format stream-json --verbose --no-session-persistence --max-budget-usd ${BUDGET:-6} \
  < /dev/null > .bench-transcript.jsonl 2> .bench-stderr.txt
echo "$(( $(date +%s) - start ))" > .bench-seconds
