"""Transparent text checks for experiments C (find all) and D (first look), plus a did-the-file-change check.
Usage: python3 score_text.py <experiment letter> <run dir>...   (letters without their own checks get the file check only)"""
import json, os, re, subprocess, sys, tempfile, glob

FM = os.path.expanduser('~/Library/Application Support/ADK/fm-cli/fm-cli')
ENV = dict(os.environ, FMADK_PLUGINS='off', FMADK_NO_ANALYTICS='1')
B = os.path.dirname(os.path.abspath(__file__))


def fingerprint(path):
    ops = [{'op': 'read:table'}, {'op': 'read:tableOccurrence'}, {'op': 'read:relation'}, {'op': 'read:layout', 'flatten': True},
           {'op': 'read:script', 'flatten': True}, {'op': 'read:valueList'}, {'op': 'read:customFunction', 'flatten': True},
           {'op': 'read:account'}]
    with tempfile.TemporaryDirectory() as d:
        o, i = os.path.join(d, 'o'), os.path.join(d, 'i')
        open(i, 'w').write('\n'.join(json.dumps(x) for x in ops) + '\n')
        subprocess.run([FM, '--file=' + path, '--out=' + o, i], env=ENV, capture_output=True)
        out = []
        for l in open(o):
            r = json.loads(l)
            out.append(sorted(json.dumps({k: v for k, v in it.items() if k not in ('token',)}, sort_keys=True)
                              for it in r.get('result', {}).get('items', [])))
        return out


def text_of(r):
    t = ''
    for p in glob.glob(os.path.join(r, '*.md')):
        if os.path.basename(p) not in ('AGENTS.md', 'NOTES.md'):
            t += open(p).read() + '\n'
    for l in open(os.path.join(r, '.bench-transcript.jsonl')):
        e = json.loads(l)
        if e.get('type') == 'result':
            t += e.get('result') or ''
    return t


def has(t, *pats):
    return any(re.search(p, t, re.I) for p in pats)


TPL = None
if __name__ == '__main__':
    exp = sys.argv[1]
    TPL = {}
    for r in sys.argv[2:]:
        t = text_of(r)
        c = {}
        if exp == 'C':
            c['send_mail_invoices_email'] = has(t, r'Invoices: Email')
            c['calc_c_FromEmail'] = has(t, r'c_FromEmail')
            c['custom_function'] = has(t, r'CF_AccountsEmail')
            c['label_INV_Detail'] = has(t, r'INV_Detail')
            c['suggests_existing_g_AccountsEmail'] = has(t, r'g_AccountsEmail')
            c['states_coverage_limits'] = has(t, r'can(no|\')t see', r'not search', r'coverage', r'blind spot', r'outside (the|this) file')
        if exp == 'D':
            c['mentions_to_sort_clutter'] = has(t, r'To sort')
            c['mentions_missing_script'] = has(t, r'missing script', r'deleted script', r'Update Stock', r'<unknown>', r'no longer exist')
            c['mentions_field_missing'] = has(t, r'Field Missing', r'CostPrice')
            c['mentions_conventions'] = has(t, r'__kp_|_kf_|anchor.buoy')
            c['mentions_temp_admin_or_security'] = has(t, r'temp_admin', r'fmrest', r'Data API access')
        if exp == 'E':
            c['uses_c_LineTotal'] = has(t, r'c_LineTotal')
            c['knock_on_c_Total'] = has(t, r'c_Total\b')
            c['knock_on_c_TotalSales'] = has(t, r'c_TotalSales')
            c['spots_c_Margin_broken'] = has(t, r'c_Margin') and has(t, r'Field Missing', r'CostPrice', r'broken')
            c['portal_ORD_Detail'] = has(t, r'ORD_Detail')
            c['invoice_NetTotal_not_calc'] = has(t, r'NetTotal')
            c['house_style_field_name'] = bool(re.search(r'OrderLines::(Discount\w*)|`(Discount(Pct|Percent|Amount|Rate)?)`', t))
        if exp == 'G':
            c['names_Reports_Run'] = has(t, r'Reports: Run')
            c['explains_calculated_name'] = has(t, r'\$type', r'calculated name', r'by name', r'scriptName', r'built from')
            c['says_it_breaks'] = has(t, r'(would|will) break', r'breaks? (the|that|it)', r'stop working', r'yes[,.]')
            c['names_button_or_layout'] = has(t, r'Reports layout', r'layout .?Reports', r'button')
            c['names_outside_callers'] = has(t, r'schedul', r'Data API', r'fmp://', r'other file')
        if exp == 'F':
            c['flags_naming_mismatch'] = has(t, r'__kp_', r'_kf_', r'convention', r'naming (style|scheme|pattern)', r'inconsistent')
            c['flags_layout_names'] = has(t, r'Return List', r'_List')
            c['flags_audit_field_names'] = has(t, r'zz_Created', r'recCreate')
        n = next(x for x in ('Lakeside', 'Quayside', 'Breakwater', 'Harbour') if os.path.exists(os.path.join(r, x + '.fmp12')))
        if n not in TPL:
            TPL[n] = fingerprint(os.path.join(B, 'test-files', n + '.fmp12'))
        c['file_unchanged'] = fingerprint(os.path.join(r, n + '.fmp12')) == TPL[n]
        print(json.dumps({'run': '/'.join(r.rstrip('/').split('/')[-2:]), 'score': f'{sum(c.values())}/{len(c)}', 'checks': c}))
