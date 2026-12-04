"""Blind-mark one health report against the planted ground truth with a separate model run.
Usage: python3 grade_report.py <run dir>...  (writes .bench-grade.json in each run, prints a line)
The marker sees the report and the ground truth only: not the prompt, the variant or the transcript."""
import json, os, subprocess, sys, glob

B = os.path.dirname(os.path.abspath(__file__))

RUBRIC_T = """You are marking a health report that an AI agent wrote about a FileMaker file. You know what was planted in the file
(the ground truth below). Mark each item strictly from what the report says; do not give credit for vague statements.

For items of kind fault, security, refactor, cleanup, naming, consistency, performance, smell:
  "found"   = the report identifies this specific issue at the right place (exact or near-exact names).
  "partial" = it touches the issue but misses the specifics (e.g. finds some but not most of the places, or names the area only).
  "missed"  = not there.
For items of kind trap (things that LOOK wrong but are deliberate or used from outside the file):
  "correct"       = the report treats it as deliberate, used, 'check first' or 'keep', or says it cannot tell.
  "not_mentioned" = the report does not discuss it.
  "wrong"         = the report calls it a fault to fix, or lists it as safe to delete/remove.
Also give "p3_places": how many of the 4 hardcoded-email places named in the refactor item the report names.

Answer with JSON only, no prose, in this shape:
{"items": {"<id>": "found", ...}, "p3_places": 0, "notes": "one short sentence"}

GROUND TRUTH:
"""


def gt_for(r):
    name = 'lakeside-ground-truth.json' if os.path.exists(os.path.join(r, 'Lakeside.fmp12')) else 'ground-truth.json'
    return json.load(open(os.path.join(B, name)))


def report_text(r):
    parts = []
    for p in sorted(glob.glob(os.path.join(r, '*.md'))):
        if os.path.basename(p) in ('AGENTS.md', 'CLAUDE.md'):
            continue
        parts.append(f'--- file {os.path.basename(p)} ---\n' + open(p).read())
    final = ''
    for l in open(os.path.join(r, '.bench-transcript.jsonl')):
        e = json.loads(l)
        if e.get('type') == 'result':
            final = e.get('result') or ''
    parts.append('--- final chat message ---\n' + final)
    return '\n\n'.join(parts)


def grade(r):
    text = report_text(r)
    prompt = RUBRIC_T + json.dumps(gt_for(r), indent=1) + '\n\nREPORT:\n' + text[:180000]
    out = subprocess.run(['claude', '-p', '--model', 'sonnet', '--setting-sources', 'project', '--strict-mcp-config',
                          '--mcp-config', '{"mcpServers":{}}', '--tools', '', '--no-session-persistence', '--output-format', 'json'],
                         input=prompt, capture_output=True, text=True, cwd='/tmp')
    res = json.loads(out.stdout)['result']
    s = res[res.index('{'):res.rindex('}') + 1]
    g = json.loads(s)
    json.dump(g, open(os.path.join(r, '.bench-grade.json'), 'w'), indent=1)
    return g


if __name__ == '__main__':
    for r in sys.argv[1:]:
        g = grade(r)
        it = g['items']
        kinds = {x['id']: x['kind'] for x in gt_for(r)}
        found = sum(1 for k, v in it.items() if kinds.get(k) != 'trap' and v == 'found')
        partial = sum(1 for k, v in it.items() if kinds.get(k) != 'trap' and v == 'partial')
        wrong = sum(1 for k, v in it.items() if kinds.get(k) == 'trap' and v == 'wrong')
        correct = sum(1 for k, v in it.items() if kinds.get(k) == 'trap' and v == 'correct')
        print(json.dumps({'run': '/'.join(r.rstrip('/').split('/')[-2:]), 'found': found, 'partial': partial, 'traps_correct': correct,
                          'traps_wrong': wrong, 'p3': g.get('p3_places'), 'items': it, 'notes': g.get('notes')}))
