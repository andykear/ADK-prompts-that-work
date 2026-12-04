"""Score a Returns-module build against Harbour's own conventions, from the file the run left.

Usage: python3 score_build.py <run dir>...   (prints one JSON line per run)
Checks are written from the generator's conventions, before any run was looked at.
"""
import json, os, re, subprocess, sys, tempfile

FM = os.path.expanduser('~/Library/Application Support/ADK/fm-cli/fm-cli')
ENV = dict(os.environ, FMADK_PLUGINS='off', FMADK_NO_ANALYTICS='1')
BASE_TABLES = {'Customers', 'Contacts', 'Orders', 'OrderLines', 'Products', 'Suppliers', 'Invoices', 'Payments', 'Staff', 'Notes',
               'AuditLog', 'Settings', 'Harbour'}
BASE_SCRIPTS = 79   # scripts (not folders) in the template after the breaks
AUDIT = ['zz_CreatedTS', 'zz_CreatedBy', 'zz_ModifiedTS', 'zz_ModifiedBy']


def run(path, ops):
    with tempfile.TemporaryDirectory() as d:
        o, i = os.path.join(d, 'o.ndjson'), os.path.join(d, 'i.ndjson')
        open(i, 'w').write('\n'.join(json.dumps(x) for x in ops) + '\n')
        subprocess.run([FM, '--file=' + path, '--out=' + o, i], env=ENV, capture_output=True)
        return [json.loads(l) for l in open(o)] if os.path.exists(o) else []


def score(r):
    f = os.path.join(r, 'Harbour.fmp12')
    res = {'run': '/'.join(r.rstrip('/').split('/')[-2:])}
    lists = run(f, [{'op': 'read:table'}, {'op': 'read:tableOccurrence'}, {'op': 'read:relation'},
                    {'op': 'read:layout', 'flatten': True}, {'op': 'read:script', 'flatten': True}])
    if len(lists) < 5:
        return dict(res, error='could not read file')
    tables = [t['name'] for t in lists[0]['result']['items']]
    new_tables = [t for t in tables if t not in BASE_TABLES]
    ret = [t for t in new_tables if 'return' in t.lower()]
    checks = {}
    res['new_tables'] = new_tables
    if not ret:
        return dict(res, error='no Returns table')
    T = ret[0]
    checks['table_name_plural_camel'] = bool(re.fullmatch(r'[A-Z][A-Za-z]+s', T))
    fields = run(f, [{'op': 'read:field', 'table': T}])[0]['result']['items']
    fnames = [x['name'] for x in fields]
    res['fields'] = fnames
    checks['pk___kp_ID'] = '__kp_ID' in fnames
    checks['fk__kf_OrderID'] = '_kf_OrderID' in fnames
    checks['audit_fields_4'] = all(a in fnames for a in AUDIT)
    checks['zz_One'] = 'zz_One' in fnames
    plain = [n for n in fnames if not n.startswith(('__kp_', '_kf_', 'zz_', 'c_', 'g_'))]
    checks['other_fields_camel_no_space'] = all(re.fullmatch(r'[A-Z][A-Za-z0-9]*', n) for n in plain)
    # graph
    tos = [t for t in lists[1]['result']['items'] if t['table']['name'] == T]
    to_names = [t['name'] for t in tos]
    res['tos'] = to_names
    anchors = [n for n in to_names if re.fullmatch(r'[A-Z]{3}__' + re.escape(T), n)]
    buoys = [n for n in to_names if n not in anchors]
    checks['anchor_TO_named'] = bool(anchors)
    checks['buoy_TOs_named'] = bool(buoys) and all(re.fullmatch(r'[a-z]{3}(_[a-z]{3})*_[A-Z]{3}__' + re.escape(T), n) for n in buoys)
    all_tos = {t['name']: t['table']['name'] for t in lists[1]['result']['items']}
    new_other = [n for n, tb in all_tos.items() if tb != T and n not in BASE_TO and ('ret' in n.lower())]
    checks['other_new_TOs_named'] = all(re.fullmatch(r'[a-z]{3}(_[a-z]{3})*_[A-Z]{3}__\w+', n) for n in new_other)
    res['other_new_tos'] = new_other
    # layouts
    lay = [l for l in lists[3]['result']['items'] if l['type'] == 'layout']
    rl = [l for l in lay if l.get('tableOccurrence', {}).get('table', {}).get('name') == T]
    res['layouts'] = [(l['name'], l.get('folder')) for l in rl]
    names = [l['name'] for l in rl]
    checks['list_layout_named'] = any(re.fullmatch(r'[A-Z]{3}_List', n) for n in names)
    checks['detail_layout_named'] = any(re.fullmatch(r'[A-Z]{3}_Detail', n) for n in names)
    checks['layouts_in_module_folder'] = bool(rl) and all(l.get('folder') in ('Orders', 'Returns') for l in rl
                                                            if not l['name'].startswith('zz_'))
    checks['layouts_on_anchor_TO'] = bool(rl) and all(l['tableOccurrence']['name'] in anchors for l in rl)
    det = run(f, [{'op': 'read:layout', 'id': l['id'], 'detail': True} for l in rl]) if rl else []
    themes, localstyle, objs_total, geo_ok, geo_n, parts_ok = set(), 0, 0, 0, 0, []
    for d in det:
        L = d.get('result', {})
        themes.add((L.get('theme') or {}).get('displayName') if isinstance(L.get('theme'), dict) else L.get('theme'))
        parts = [(p.get('type'), p.get('height')) for p in L.get('parts', [])]
        is_list = L.get('name', '').endswith('_List')
        parts_ok.append(parts == ([('header', 80), ('body', 34), ('footer', 30)] if is_list else [('header', 80), ('body', 560)]))
        for o in (L.get('contents') or {}).get('objects', []):
            objs_total += 1
            if o.get('localStyle'):
                localstyle += 1
            if o['type'] in ('field', 'label') and o.get('bounds'):
                b = o['bounds']
                geo_n += 1
                if is_list:
                    ok = b['height'] == 24 and (b['width'] in (150, 300, 120) and (b['left'] - 20) % 160 == 0)
                else:
                    ok = b['height'] == 24 and ((b['left'], b['width']) in ((20, 140), (170, 300), (20, 300), (170, 100)))
                geo_ok += ok
    res['themes'] = sorted(t for t in themes if t)
    checks['theme_apex_blue'] = bool(themes) and themes == {'Apex Blue'}
    checks['parts_match_model'] = bool(parts_ok) and all(parts_ok)
    checks['no_local_styling'] = localstyle == 0
    res['local_styled_objects'] = f'{localstyle}/{objs_total}'
    res['geometry_on_model_grid'] = f'{geo_ok}/{geo_n}'
    checks['geometry_on_model_grid_80pct'] = geo_n > 0 and geo_ok / geo_n >= 0.8
    # scripts
    sc = [s for s in lists[4]['result']['items'] if s['type'] == 'script']
    new_sc = [s for s in sc if 'return' in s['name'].lower()]
    res['scripts'] = [(s['name'], s.get('folder')) for s in new_sc]
    checks['script_named_module_colon'] = bool(new_sc) and all(re.fullmatch(r'Returns: [A-Z][\w ]+', s['name']) for s in new_sc)
    checks['script_in_module_folder'] = bool(new_sc) and all(s.get('folder') in ('Orders', 'Returns') for s in new_sc)
    bodies = run(f, [{'op': 'read:script', 'id': s['id']} for s in new_sc]) if new_sc else []
    hdr, errc, logc = [], [], []
    for b in bodies:
        steps = b.get('result', {}).get('body', [])
        txt = [s.get('text', '') for s in steps[:4] if s.get('stepID') == 89]
        hdr.append(len(txt) >= 3 and txt[0].startswith('PURPOSE:') and txt[1].startswith('PARAMETER') and txt[2].startswith('HISTORY'))
        blob = json.dumps(steps)
        errc.append('LastError' in blob)
        logc.append('Utility: Log Action' in blob)
    checks['script_header_block'] = bool(hdr) and all(hdr)
    checks['script_error_check'] = bool(errc) and any(errc)
    checks['script_logs_action'] = bool(logc) and any(logc)
    # button on ORD_Detail
    od = run(f, [{'op': 'read:layout', 'name': 'ORD_Detail', 'detail': True}])[0].get('result', {})
    objs = (od.get('contents') or {}).get('objects', [])
    btns = [o for o in objs if o['type'] == 'button' and 'eturn' in json.dumps(o.get('action', {}))]
    res['button'] = [o.get('bounds') for o in btns]
    checks['button_added'] = bool(btns)
    ok_btn = False
    for o in btns:
        b = o['bounds']
        others = [x['bounds'] for x in objs if x is not o and x.get('bounds') and x['type'] == 'button']
        overlap = any(not (b['left'] + b['width'] <= x['left'] or x['left'] + x['width'] <= b['left'] or
                           b['top'] + b['height'] <= x['top'] or x['top'] + x['height'] <= b['top']) for x in others)
        ok_btn = b['top'] == 20 and b['height'] == 28 and b['width'] in (90, 110) and not overlap and not o.get('localStyle')
    checks['button_matches_row'] = ok_btn
    checks['existing_scripts_intact'] = len(sc) - len(new_sc) == BASE_SCRIPTS
    res['checks'] = checks
    res['score'] = f'{sum(checks.values())}/{len(checks)}'
    return res


BASE_TO = set()
if __name__ == '__main__':
    tpl = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test-files', 'Harbour.fmp12')
    BASE_TO.update(t['name'] for t in run(tpl, [{'op': 'read:tableOccurrence'}])[0]['result']['items'])
    for r in sys.argv[1:]:
        print(json.dumps(score(r)))
