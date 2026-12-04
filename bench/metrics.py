"""Per-run metrics from a bench run folder. Usage: python3 metrics.py <run dir>... (prints JSON lines)"""
import json, os, sys, collections


def metrics(r):
    m = {'run': os.path.relpath(r, os.path.dirname(os.path.dirname(os.path.dirname(r))))}
    try:
        m['seconds'] = int(open(os.path.join(r, '.bench-seconds')).read())
    except Exception:
        m['seconds'] = None
    usage, peak, total_in, out = {}, 0, 0, 0
    tools, skills = collections.Counter(), []
    result = {}
    tool_out, fm_cmds = 0, 0
    tp = os.path.join(r, '.bench-transcript.jsonl')
    for line in open(tp) if os.path.exists(tp) else []:
        try:
            e = json.loads(line)
        except Exception:
            continue
        if e.get('type') == 'assistant' and not e.get('parent_tool_use_id'):
            msg = e.get('message', {})
            mid = msg.get('id')
            for b in msg.get('content', []):
                if b.get('type') == 'tool_use':
                    tools[b['name']] += 1
                    if b['name'] == 'Skill':
                        skills.append(b.get('input', {}).get('skill'))
            u = msg.get('usage', {})
            ctx = u.get('input_tokens', 0) + u.get('cache_read_input_tokens', 0) + u.get('cache_creation_input_tokens', 0)
            prev = usage.get(mid, (0, 0))
            usage[mid] = (max(prev[0], ctx), max(prev[1], u.get('output_tokens', 0)))
        if e.get('type') == 'user' and not e.get('parent_tool_use_id'):
            for b in (e.get('message', {}).get('content') or []):
                if isinstance(b, dict) and b.get('type') == 'tool_result':
                    c = b.get('content')
                    tool_out += len(c) if isinstance(c, str) else sum(len(x.get('text', '')) for x in c or [] if isinstance(x, dict))
        if e.get('type') == 'assistant' and not e.get('parent_tool_use_id'):
            for b in e['message'].get('content', []):
                if b.get('type') == 'tool_use' and b['name'] == 'Bash':
                    cmd = b['input'].get('command', '')
                    if 'fm-cli' in cmd or 'filemaker ' in cmd or 'filemaker"' in cmd:
                        fm_cmds += 1
        if e.get('type') == 'result':
            result = e
    seen = usage
    for c_, o_ in usage.values():
        peak = max(peak, c_); total_in += c_; out += o_
    out = (result.get('usage') or {}).get('output_tokens', out)
    m.update(cost=round(result.get('total_cost_usd') or 0, 3), turns=result.get('num_turns'), api_calls=len(seen),
             peak_ctx=peak, total_in=total_in, out=out, is_error=result.get('is_error'), stop=result.get('subtype'))
    calls, fm_bytes, adk = 0, 0, 0
    cp = os.path.join(r, '.bench-calls.tsv')
    if os.path.exists(cp):
        for l in open(cp):
            p = l.rstrip('\n').split('\t')
            if len(p) > 1 and p[1] == 'adk':
                adk += 1
            elif len(p) >= 3:
                calls += 1
                fm_bytes += int(p[2] or 0)
    m.update(tool_out_kb=round(tool_out/1024,1), fm_bash_cmds=fm_cmds, fm_calls_logged=calls, fm_stdout_kb=round(fm_bytes / 1024, 1), adk_calls=adk, skills=skills,
             tools=dict(tools))
    return m


if __name__ == '__main__':
    for r in sys.argv[1:]:
        print(json.dumps(metrics(r)))
