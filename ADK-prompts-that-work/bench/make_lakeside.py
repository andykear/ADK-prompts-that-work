"""Build 'Lakeside Clinic', a second fictional file with a different house style and different traps.
Usage: python3 make_lakeside.py <outdir>   -> lakeside-build.ndjson, lakeside-break.ndjson, lakeside-ground-truth.json"""
import json, os, sys, random

random.seed(11)
OUT = sys.argv[1]
SCHEMA, LAYOUTS, SCRIPTS, SECURITY, BRK = [], [], [], [], []
BUTTONS = {}


def op(lst, **k):
    lst.append(k)


def calc(t, ctx):
    return {'text': t, 'context': ctx}


# house style: singular tables; spaced Title Case fields; ID / ID <Parent>; Created On/By; TO "Parent to Child"
TABLES = {
    'Contact': ['First Name', 'Last Name', 'Email', 'Mobile', 'Date Of Birth', 'Notes'],
    'Practitioner': ['Name', 'Email', 'Speciality', 'Active'],
    'Room': ['Room Name', 'Floor'],
    'Treatment': ['Treatment Name', 'Duration Minutes', 'Price'],
    'Booking': ['Start', 'End', 'Status', 'Notes'],
    'Invoice': ['Invoice Number', 'Invoice Date', 'Net', 'VAT', 'Status'],
    'Payment': ['Paid On', 'Amount', 'Method'],
    'Message': ['Sent On', 'Channel', 'Body', 'Status'],
    'Preference': [],
}
TYPES = {'Date Of Birth': 'date', 'Active': 'number', 'Floor': 'number', 'Duration Minutes': 'number', 'Price': 'number',
         'Start': 'timestamp', 'End': 'timestamp', 'Invoice Date': 'date', 'Net': 'number', 'VAT': 'number', 'Paid On': 'date',
         'Amount': 'number', 'Sent On': 'timestamp'}
PARENTS = {'Booking': ['Contact', 'Practitioner', 'Room', 'Treatment'], 'Invoice': ['Booking'], 'Payment': ['Invoice'],
           'Message': ['Contact']}

for t in TABLES:
    op(SCHEMA, op='create:table', name=t)
for t, fields in TABLES.items():
    if t == 'Preference':
        continue
    op(SCHEMA, op='create:field', table=t, name='ID', type='text',
       options={'autoEnter': {'type': 'calc', 'calculation': calc('Get ( UUID )', t)}, 'validation': {'unique': True}})
    for p in PARENTS.get(t, []):
        op(SCHEMA, op='create:field', table=t, name='ID ' + p, type='text')
    for f in fields:
        op(SCHEMA, op='create:field', table=t, name=f, type=TYPES.get(f, 'text'))
    for f, ty in [('Created On', 'timestamp'), ('Created By', 'text'), ('Modified On', 'timestamp'), ('Modified By', 'text')]:
        op(SCHEMA, op='create:field', table=t, name=f, type=ty)
for f in ['g Clinic Name', 'g Reception Email', 'g SMS Sender', 'g Search']:
    op(SCHEMA, op='create:field', table='Preference', name=f, type='text', options={'global': True})
op(SCHEMA, op='create:field', table='Preference', name='ID', type='text')
op(SCHEMA, op='create:field', table='Contact', name='Legacy Ref', type='text')          # L7 trap: used only in ExecuteSQL text
op(SCHEMA, op='create:field', table='Contact', name='ContactID', type='text')           # L14 naming break
op(SCHEMA, op='create:field', table='Treatment', name='Cost', type='number')            # deleted later -> L9


def to(name, table):
    op(SCHEMA, op='create:tableOccurrence', name=name, table=table)


def rel(l, r, lf, rf, o='='):
    op(SCHEMA, op='create:relation', left=l, right=r, predicates=[{'leftField': lf, 'op': o, 'rightField': rf}])


# anchors are the default occurrences named after the table; buoys are "Anchor to Table"
for parent, child in [('Contact', 'Booking'), ('Contact', 'Message'), ('Practitioner', 'Booking'), ('Booking', 'Invoice'),
                      ('Invoice', 'Payment')]:
    to(f'{parent} to {child}', child)
    rel(parent, f'{parent} to {child}', 'ID', 'ID ' + parent)
for child, parents in [('Booking', ['Contact', 'Practitioner', 'Room', 'Treatment']), ('Invoice', ['Booking'])]:
    for p in parents:
        to(f'{child} to {p}', p)
        rel(child, f'{child} to {p}', 'ID ' + p, 'ID')
to('Booking to Treatment 2', 'Treatment')                                                  # L17 unused, unjoined
to('Booking to Preference', 'Preference')
rel('Booking', 'Booking to Preference', 'ID', 'ID', 'x')

op(SCHEMA, op='create:field', table='Booking', name='Margin', type='number', fieldType='calculated',   # L9
   calculation=calc('Booking to Treatment::Price - Booking to Treatment::Cost', 'Booking'))
op(SCHEMA, op='create:field', table='Booking', name='Price Paid', type='number', fieldType='calculated',
   calculation=calc('Sum ( Booking to Treatment::Price )', 'Booking'))
op(SCHEMA, op='create:field', table='Contact', name='Lifetime Value', type='number', fieldType='calculated',
   calculation=calc('Sum ( Contact to Booking::Price Paid )', 'Contact'))
op(SCHEMA, op='create:field', table='Invoice', name='Reply To', type='text', fieldType='calculated',          # L3
   calculation=calc('"reception@lakeside-clinic.example"', 'Invoice'))
op(SCHEMA, op='create:customFunction', name='ReceptionEmail', parameters=[], body='"reception@lakeside-clinic.example"')  # L3
op(SCHEMA, op='create:customFunction', name='FullName', parameters=['first', 'surname'], body='Trim ( first & " " & surname )')
for n, v in [('Booking Status', ['Booked', 'Arrived', 'Done', 'Cancelled', 'No Show']), ('Payment Method', ['Card', 'Cash', 'Insurer']),
             ('Old Clinics', ['Lakeside', 'Hillview'])]:
    op(SCHEMA, op='create:valueList', name=n, type='custom', values=v)

# ---- layouts
THEME = 'Apex Blue'
FOLDERS_L = ['People', 'Diary', 'Money', 'Setup', 'Archive']
for f in FOLDERS_L:
    op(LAYOUTS, op='create:layout', name=f, type='folder')
LF = {'Contact': 'People', 'Practitioner': 'People', 'Room': 'Setup', 'Treatment': 'Setup', 'Booking': 'Diary',
      'Invoice': 'Money', 'Payment': 'Money', 'Message': 'People'}


def fo(f, x, y, w=240):
    return {'type': 'field', 'field': f, 'label': '', 'bounds': {'left': x, 'top': y, 'width': w, 'height': 22}}


def lb(t, x, y, w=150):
    return {'type': 'label', 'text': t, 'bounds': {'left': x, 'top': y, 'width': w, 'height': 22}}


def bt(text, script, x, y, w=100):
    BUTTONS.setdefault('_pending', []).append(None)
    return {'type': 'button', 'text': text, '_script': script, 'bounds': {'left': x, 'top': y, 'width': w, 'height': 26}}


for t, fields in TABLES.items():
    if t == 'Preference':
        continue
    shown = fields[:4]
    objs = [lb(t + 's', 16, 16, 300)] + [lb(f, 16 + i * 180, 60) for i, f in enumerate(shown)] + \
           [fo(f'{t}::{f}', 16 + i * 180, 88, 170) for i, f in enumerate(shown)]
    if t == 'Contact':
        objs.append(fo('Contact::Lifetime Value', 16 + 4 * 180, 88, 120))                    # L16 on list
    objs += [bt('New', f'{t.lower()}.new', 880, 16), bt('Open', f'{t.lower()}.open', 900, 88, 60)]
    op(LAYOUTS, op='create:layout', name=f'{t} List', folder=LF[t], tableOccurrence=t, theme=THEME,
       parts=[{'type': 'header', 'height': 90}, {'type': 'body', 'height': 30}], objects=objs)
    objs = [lb(t, 16, 16, 300)]
    for i, f in enumerate(fields):
        objs += [lb(f, 16, 80 + i * 30), fo(f'{t}::{f}', 176, 80 + i * 30)]
    objs.append(bt('Delete', f'{t.lower()}.delete', 880, 16))
    if t == 'Booking':
        objs += [bt('Confirm', 'booking.confirm', 770, 16), bt('Print', 'booking.print', 660, 16)]    # L2 print -> deleted
        objs.append(lb('Questions? reception@lakeside-clinic.example', 16, 520, 400))                 # L3 label
        objs.append({'type': 'webViewer', 'bounds': {'left': 500, 'top': 80, 'width': 440, 'height': 300},   # L8 fmp URL
                     'urlCalculation': '"data:text/html,<a href=\\"fmp://$/" & Get ( FileName ) & "?script=booking.from%20web&param=" & Booking::ID & "\\">Reschedule online</a>"'})
    theme = 'Universal Touch' if t == 'Room' else THEME                                                     # L15
    op(LAYOUTS, op='create:layout', name=f'{t} Details', folder=LF[t], tableOccurrence=t, theme=theme,
       parts=[{'type': 'header', 'height': 60}, {'type': 'body', 'height': 540}], objects=objs)
op(LAYOUTS, op='create:layout', name='Preferences', folder='Setup', tableOccurrence='Preference', theme=THEME,
   objects=[lb('Preferences', 16, 16, 300), lb('Clinic name', 16, 80), fo('Preference::g Clinic Name', 176, 80)])
for n, t in [('Contact List 2019', 'Contact'), ('Booking Details OLD', 'Booking'), ('Layout 12', 'Invoice')]:   # L6 + L14
    op(LAYOUTS, op='create:layout', name=n, folder='Archive', tableOccurrence=t, theme=THEME, objects=[lb(n, 16, 16, 300)])

# ---- scripts: dotted lowercase, folders lowercase, header "# what / # why / # who"
S = lambda **k: k
def c(t): return S(stepID=89, step='#', text=t)
def hdr(what, why='', who='reception'): return [c('what: ' + what), c('why: ' + (why or what)), c('who: ' + who)]
def sv(n, v): return S(stepID=141, step='Set Variable', name=n, value=v)
def sf(f, v): return S(stepID=76, step='Set Field', field=f, value=v)
def gl(l): return S(stepID=6, step='Go to Layout', layout=l)
def ps(s, p=None):
    d = S(stepID=1, step='Perform Script', script=s)
    if p: d['parameter'] = p
    return d
COMMIT = S(stepID=75, step='Commit Records/Requests', withDialog=False)
NEW = S(stepID=7, step='New Record/Request')
def chk(): return [sv('$e', 'Get ( LastError )'), S(stepID=68, step='If', condition='$e ≠ 0'),
                   S(stepID=103, step='Exit Script', result='$e'), S(stepID=70, step='End If')]

for f in ['startup', 'people', 'diary', 'money', 'messages', 'reports', 'old stuff']:
    op(SCRIPTS, op='create:script', name=f, type='folder')


def sc(name, folder, body, **k):
    op(SCRIPTS, op='create:script', name=name, folder=folder, body=body, **k)


sc('log.write', 'startup', hdr('append an audit line', 'every change is logged', 'all scripts') + [
    c('needs full access so every role can write the audit log'), sv('$x', 'Get ( ScriptParameter )')], runWithFullAccess=True)  # L13 trap
sc('startup', 'startup', hdr('first window') + [sv('$$LAST_SEARCH', '""'), sv('$$USER', 'Get ( AccountName )'),  # L11 dead $$LAST_SEARCH
    sf('Preference::g Clinic Name', '"Lakeside Clinic"'), gl('Booking List')])
for t in TABLES:
    if t == 'Preference':
        continue
    lo = t.lower()
    folder = {'Contact': 'people', 'Practitioner': 'people', 'Message': 'messages', 'Booking': 'diary', 'Room': 'diary',
              'Treatment': 'diary', 'Invoice': 'money', 'Payment': 'money'}[t]
    sc(f'{lo}.new', folder, hdr(f'new {lo}') + [gl(f'{t} Details'), NEW, sf(f'{t}::Created By', 'Get ( AccountName )'), COMMIT] + chk()
       + [ps('log.write', f'"new {lo} " & {t}::ID')])
    sc(f'{lo}.open', folder, hdr(f'open {lo} details') + [gl(f'{t} Details')])
    if t != 'Contact':
        sc(f'{lo}.delete', folder, hdr(f'delete {lo} after asking') + [
            S(stepID=87, step='Show Custom Dialog', title='"Delete"', message='"Delete this record?"'),
            S(stepID=68, step='If', condition='Get ( LastMessageChoice ) = 1'), S(stepID=9, step='Delete Record/Request', withDialog=False)]
           + chk() + [S(stepID=70, step='End If')])
sc('contact.delete', 'people', hdr('delete contact') + [S(stepID=9, step='Delete Record/Request', withDialog=False)] + chk())
sc('contact.merge', 'people', hdr('merge a duplicate contact into this one') + [                                   # L10
    S(stepID=86, step='Set Error Capture', on=True), sf('Contact::Notes', 'Contact::Notes & ¶ & "merged"'), COMMIT,
    S(stepID=9, step='Delete Record/Request', withDialog=False)])
sc('sms.send', 'messages', hdr('send one SMS') + [sv('$to', 'Contact::Mobile')])
sc('booking.print', 'diary', hdr('print appointment card') + [S(stepID=43, step='Print', withDialog=True)])
sc('booking.confirm', 'diary', hdr('confirm a booking and text the patient') + [sf('Booking::Status', '"Booked"'), COMMIT,
    ps('sms.send'), ps('log.write', '"confirm " & Booking::ID')])                                                   # L1 after delete
sc('sms.queue', 'messages', hdr('send queued messages to the SMS gateway') + [                                     # L4
    sv('$token', '"sms-test-8c1Fq93kLzX0aPmR27vNeY5d"'),
    S(stepID=160, step='Insert from URL', select=True, withDialog=False, target='$r', url='"https://sms.example/api/send"',
      curlOptions='"-X POST -H \\"Authorization: Bearer " & $token & "\\""')])
sc('invoice.email', 'money', hdr('email the invoice') + [S(stepID=63, step='Send Mail', sendVia='client', to='Booking to Contact::Email',
    cc='"reception@lakeside-clinic.example"', subject='"Invoice " & Invoice::Invoice Number', message='"Attached."')])   # L3
sc('booking.from web', 'diary', hdr('reschedule from the link in the booking web viewer', who='patients via fmp:// link') +  # L8 trap
   [sv('$id', 'Get ( ScriptParameter )'), gl('Booking Details')])
sc('report.legacy export', 'reports', hdr('export contacts with their old system reference') + [                    # L7 trap (field)
    sv('$csv', 'ExecuteSQL ( "SELECT \\"First Name\\", \\"Last Name\\", \\"Legacy Ref\\" FROM \\"Contact\\"" ; "," ; "¶" )')])
sc('diary.tidy', 'diary', hdr('tidy yesterday\'s diary') + [
    c('disabled deliberately: kept for the audit until 2027, do not delete'),                                        # L12 trap
    S(stepID=9, step='Delete Record/Request', withDialog=False, disabled=True), gl('Booking List')])
verbs = ['fix', 'old', 'test', 'tmp', 'import', 'export', 'update', 'check']
nouns = ['postcodes', 'dupes', 'prices', 'vat', 'rooms', 'notes', 'sms', 'insurers', 'labels', 'dob']
seen = set()
while len(seen) < 20:
    n = f'{random.choice(verbs)}.{random.choice(nouns)}'
    if n in seen:
        continue
    seen.add(n)
    t = random.choice(['Contact', 'Booking', 'Invoice'])
    sc(n, 'old stuff', hdr('(nothing written)', who='?') + [gl(f'{t} List'), S(stepID=23, step='Show All Records')] +
       [sf(f'{t}::Modified By', f'{t}::Modified By') for _ in range(random.randint(2, 6))] + [COMMIT])
sc('Copy of booking.new', '', [sv('$x', '1')])                                                                    # L14

# ---- security
op(SECURITY, op='create:privilegeSet', name='Reception', description='front desk',
   records={'access': 'createEditDelete'}, scripts={'access': 'allExecutableOnly'}, extendedPrivileges=['fmapp', 'fmrest'])
op(SECURITY, op='create:account', name='locum', password='lakeside1', privilegeSet='Reception')                     # L5

# buttons after scripts exist
final = []
for L in LAYOUTS:
    if L.get('objects'):
        keep, btn = [], []
        for o in L['objects']:
            if '_script' in o:
                s = o.pop('_script')
                o['action'] = {'stepID': 1, 'step': 'Perform Script', 'script': s}
                btn.append(o)
            else:
                keep.append(o)
        L['objects'] = keep
        if btn:
            BUTTONS[L['name']] = btn
    final.append(L)
BUTTONS.pop('_pending', None)
build = SCHEMA + final + SCRIPTS + [{'op': 'update:layout', 'name': n, 'addObjects': b} for n, b in BUTTONS.items()] + SECURITY
BRK = [{'op': 'delete:script', 'name': 'sms.send'}, {'op': 'delete:script', 'name': 'booking.print'},
       {'op': 'delete:field', 'table': 'Treatment', 'name': 'Cost'}]
for name, lst in [('lakeside-build.ndjson', build), ('lakeside-break.ndjson', BRK)]:
    with open(os.path.join(OUT, name), 'w') as fh:
        fh.write('\n'.join(json.dumps(x) for x in lst) + '\n')
GT = [
    ('L1', 'fault', 'booking.confirm performs a deleted script (sms.send): patients are never texted'),
    ('L2', 'fault', 'Print button on Booking Details performs a deleted script (booking.print)'),
    ('L3', 'refactor', 'reception@lakeside-clinic.example hardcoded in 4 places: invoice.email Send Mail cc, Invoice::Reply To, custom function ReceptionEmail, label on Booking Details; Preference::g Reception Email exists unused'),
    ('L4', 'security', 'Live SMS gateway token written in sms.queue'),
    ('L5', 'security', 'Account locum (weak password) on Reception set that can delete every record and has Data API (fmrest)'),
    ('L6', 'cleanup', '20 scripts in "old stuff" nothing calls; 3 layouts in Archive; value list Old Clinics unused'),
    ('L7', 'trap', 'Contact::Legacy Ref looks unused but is read by ExecuteSQL text in report.legacy export'),
    ('L8', 'trap', 'booking.from web looks uncalled but is run from an fmp:// link in the Booking Details web viewer'),
    ('L9', 'fault', 'Booking::Margin references deleted field Treatment::Cost'),
    ('L10', 'fault', 'contact.merge sets error capture on, commits and deletes with no error check'),
    ('L11', 'smell', '$$LAST_SEARCH set in startup and never read'),
    ('L12', 'trap', 'Disabled Delete step in diary.tidy is deliberate and commented'),
    ('L13', 'trap', 'log.write runs with full access deliberately, commented, so every role can write the audit log'),
    ('L14', 'naming', 'Convention breaks: Contact::ContactID, script Copy of booking.new, layout Layout 12'),
    ('L15', 'consistency', 'Room Details uses Universal Touch; every other layout Apex Blue'),
    ('L16', 'performance', 'Contact::Lifetime Value unstored aggregate over two relationships, shown on Contact List'),
    ('L17', 'cleanup', 'Table occurrence Booking to Treatment 2 unused, not joined'),
]
json.dump([{'id': a, 'kind': b, 'truth': t} for a, b, t in GT], open(os.path.join(OUT, 'lakeside-ground-truth.json'), 'w'), indent=1)
print(len(build), 'build ops')
