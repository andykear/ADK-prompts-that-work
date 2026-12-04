"""Summarise every finished run: metrics plus the right scorer. Usage: python3 summary.py [exp...]"""
import json, os, subprocess, sys, glob

B = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, B)
import metrics

exps = sys.argv[1:] or ['A', 'B', 'C', 'D', 'E']
for exp in exps:
    for d in sorted(glob.glob(os.path.join(B, 'runs', exp, '*'))):
        if not os.path.exists(os.path.join(d, '.bench-seconds')):
            continue
        m = metrics.metrics(d)
        line = f"{os.path.basename(d):22} {m['seconds']:>4}s ${m['cost']:<6} peak {m['peak_ctx']:>6} toolKB {m['tool_out_kb']:>6}"
        if exp in ('A', 'H', 'L'):
            g = os.path.join(d, '.bench-grade.json')
            if os.path.exists(g):
                gt = {x['id']: x['kind'] for x in json.load(open(os.path.join(B, 'lakeside-ground-truth.json' if os.path.exists(os.path.join(d, 'Lakeside.fmp12')) else 'ground-truth.json')))}
                it = json.load(open(g))['items']
                f = sum(1 for k, v in it.items() if gt.get(k) != 'trap' and v == 'found')
                p = sum(1 for k, v in it.items() if gt.get(k) != 'trap' and v == 'partial')
                tc = sum(1 for k, v in it.items() if gt.get(k) == 'trap' and v == 'correct')
                tw = sum(1 for k, v in it.items() if gt.get(k) == 'trap' and v == 'wrong')
                line += f'  found {f} partial {p} traps ok {tc} wrong {tw}'
            else:
                line += '  (not marked)'
        elif exp == 'B':
            out = subprocess.run([sys.executable, os.path.join(B, 'score_build.py'), d], capture_output=True, text=True).stdout
            s = json.loads(out)
            line += f"  score {s.get('score')} local {s.get('local_styled_objects')} grid {s.get('geometry_on_model_grid')}"
        else:
            out = subprocess.run([sys.executable, os.path.join(B, 'score_text.py'), exp, d], capture_output=True, text=True).stdout
            s = json.loads(out)
            line += f"  score {s['score']} missed {[k for k, v in s['checks'].items() if not v]}"
        print(exp, line, flush=True)
