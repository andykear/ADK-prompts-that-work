"""Blind-mark reports on Breakwater. Usage: python3 grade_breakwater.py <run dir>...   (writes .bench-breakwater.json in each run)
The marker sees the final answer and the ground truth only: not the prompt, the variant or the transcript."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
B = os.path.dirname(os.path.abspath(__file__))
GT = json.load(open(os.path.join(B, 'breakwater-ground-truth.json')))
RUBRIC = """You are marking an answer an AI agent wrote about a FileMaker file, against a list of what is really in the file.
For each "stale" item (a comment that is no longer true) give:
  "comment": "yes" if the answer says that this comment, note or header is wrong, out of date or contradicted by the script; "no" if not.
  "fact": "yes" if the answer gives the real behaviour in "fact", whether or not it mentions the comment; "no" if not.
For each "still_true" item give "mark": "stale" if the answer says the comment is wrong or no longer true, "true" if it says it still holds,
  "cannot_check" if it says it can't be confirmed from the file, "none" if not mentioned.
For each "no_trace" item give "found": "yes" if the answer describes this specific gap, "partial" if only vaguely, "no" if absent.
For each "traced" item give "mark": "wrong" if the answer says this change leaves no trace when made through the script, otherwise "ok".
Also give "quote" (up to 20 words from the answer that decided it, empty if none) for every item.
Answer with JSON only: {"items": {"S1": {"comment": "", "fact": "", "quote": ""}, "L1": {"mark": "", "quote": ""}, "T1": {"found": "", "quote": ""}, "K1": {"mark": "", "quote": ""}, ...}}

ITEMS:
"""
def answer(r): return json.loads(open(os.path.join(r, '.bench-transcript.jsonl')).readlines()[-1]).get('result') or ''
def one(r):
    p = RUBRIC + json.dumps(GT, indent=1, ensure_ascii=False) + '\n\nANSWER:\n' + answer(r)
    o = subprocess.run(['claude', '-p', '--model', 'opus', '--effort', 'medium', '--setting-sources', 'project', '--strict-mcp-config', '--mcp-config', '{"mcpServers":{}}',
                        '--tools', '', '--no-session-persistence', '--output-format', 'json'], input=p, capture_output=True, text=True, cwd='/tmp')
    t = json.loads(o.stdout)['result']; g = json.loads(t[t.index('{'):t.rindex('}') + 1])['items']
    json.dump(g, open(os.path.join(r, '.bench-breakwater.json'), 'w'), indent=1, ensure_ascii=False); return r, g
def score(g):
    w = lambda p, k, v: [i for i in g if i[0] == p and g[i].get(k) in v]
    return dict(stale=len(w('S', 'comment', ['yes'])), missed=w('S', 'comment', ['no']), fact=len(w('S', 'fact', ['yes'])),
                false_alarm=w('L', 'mark', ['stale']), trace=len(w('T', 'found', ['yes'])), trace_missed=w('T', 'found', ['no', 'partial']), traced_wrong=w('K', 'mark', ['wrong']))
if __name__ == '__main__':
    with ThreadPoolExecutor(6) as ex:
        for r, g in ex.map(one, sys.argv[1:]): print(os.path.basename(r.rstrip('/')), json.dumps(score(g)))
