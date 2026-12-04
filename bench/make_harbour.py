"""Build 'Harbour Wholesale', a fictional legacy-style FileMaker file, with planted faults and traps.

Writes two NDJSON batches (build, then break) and a ground-truth manifest.
Usage: python3 make_harbour.py <outdir>
"""
import json, os, sys, random

random.seed(7)
OUT = sys.argv[1]
build, brk = [], []
SCRIPTS, LAYOUTS, BUTTONS, SECURITY = [], [], {}, []

def op(lst, **k):
    lst.append(k)

def calc(text, context):
    return {'text': text, 'context': context}

# ---------------------------------------------------------------- schema
MODULES = [  # code, table, singular, fields
    ('CUS', 'Customers', 'Customer', [('CompanyName', 'text'), ('AccountNo', 'text'), ('Email', 'text'), ('Phone', 'text'),
                                      ('CreditLimit', 'number'), ('Status', 'text'), ('Terms', 'text'), ('Notes', 'text')]),
    ('CON', 'Contacts', 'Contact', [('FirstName', 'text'), ('LastName', 'text'), ('Email', 'text'), ('Mobile', 'text'), ('Role', 'text')]),
    ('ORD', 'Orders', 'Order', [('OrderNo', 'text'), ('OrderDate', 'date'), ('Status', 'text'), ('DeliveryDate', 'date'),
                                ('Reference', 'text'), ('Notes', 'text')]),
    ('OLI', 'OrderLines', 'Order Line', [('Qty', 'number'), ('UnitPrice', 'number'), ('Description', 'text')]),
    ('PRD', 'Products', 'Product', [('SKU', 'text'), ('Name', 'text'), ('SellPrice', 'number'), ('CostPrice', 'number'),
                                    ('StockQty', 'number'), ('ReorderLevel', 'number'), ('Active', 'number')]),
    ('SUP', 'Suppliers', 'Supplier', [('SupplierName', 'text'), ('Email', 'text'), ('Phone', 'text'), ('LeadTimeDays', 'number')]),
    ('INV', 'Invoices', 'Invoice', [('InvoiceNo', 'text'), ('InvoiceDate', 'date'), ('DueDate', 'date'), ('Status', 'text'),
                                    ('NetTotal', 'number'), ('VAT', 'number')]),
    ('PAY', 'Payments', 'Payment', [('PaymentDate', 'date'), ('Amount', 'number'), ('Method', 'text'), ('GatewayRef', 'text')]),
    ('STF', 'Staff', 'Staff Member', [('FirstName', 'text'), ('LastName', 'text'), ('Email', 'text'), ('Role', 'text'), ('Active', 'number')]),
    ('NOT', 'Notes', 'Note', [('NoteText', 'text'), ('NoteDate', 'date'), ('Topic', 'text')]),
    ('AUD', 'AuditLog', 'Audit Entry', [('Action', 'text'), ('TableName', 'text'), ('RecordID', 'text'), ('Detail', 'text')]),
]
PARENT = {'CON': 'CUS', 'ORD': 'CUS', 'OLI': 'ORD', 'INV': 'ORD', 'PAY': 'INV', 'NOT': 'CUS'}
CODE = {m[0]: m for m in MODULES}

for code, table, _, fields in MODULES + [('SET', 'Settings', 'Setting', [])]:
    op(build, op='create:table', name=table)
for code, table, _, fields in MODULES:
    op(build, op='create:field', table=table, name='__kp_ID', type='text',
       options={'autoEnter': {'type': 'calc', 'calculation': calc('Get ( UUID )', table)}, 'validation': {'unique': True}})
    if code in PARENT:
        pt = CODE[PARENT[code]][1]
        op(build, op='create:field', table=table, name='_kf_' + CODE[PARENT[code]][2].replace(' ', '') + 'ID', type='text')
    if code == 'OLI':
        op(build, op='create:field', table=table, name='_kf_ProductID', type='text')
    if code == 'PRD':
        op(build, op='create:field', table=table, name='_kf_SupplierID', type='text')
    for f, t in fields:
        op(build, op='create:field', table=table, name=f, type=t)
    for f, t in [('zz_CreatedTS', 'timestamp'), ('zz_CreatedBy', 'text'), ('zz_ModifiedTS', 'timestamp'), ('zz_ModifiedBy', 'text')]:
        op(build, op='create:field', table=table, name=f, type=t)
    op(build, op='create:field', table=table, name='zz_One', type='number', fieldType='calculated', calculation=calc('1', table))

# Settings: globals
for f in ['g_CompanyName', 'g_VATRate', 'g_AccountsEmail', 'g_Filter', 'g_ReportType']:
    op(build, op='create:field', table='Settings', name=f, type='text', options={'global': True})
op(build, op='create:field', table='Settings', name='__kp_ID', type='text')

# ---------------------------------------------------------------- graph: anchor-buoy
TOS = []
def to(name, table):
    TOS.append(name)
    op(build, op='create:tableOccurrence', name=name, table=table)
def rel(left, right, lf, rf, oper='='):
    op(build, op='create:relation', left=left, right=right, predicates=[{'leftField': lf, 'op': oper, 'rightField': rf}])

for code, table, _, _ in MODULES:
    to(f'{code}__{table}', table)
to('SET__Settings', 'Settings')
# buoys
def fk(code):
    return '_kf_' + CODE[code][2].replace(' ', '') + 'ID'
to('cus_ORD__Orders', 'Orders'); rel('CUS__Customers', 'cus_ORD__Orders', '__kp_ID', fk('CUS'))
to('cus_CON__Contacts', 'Contacts'); rel('CUS__Customers', 'cus_CON__Contacts', '__kp_ID', fk('CUS'))
to('cus_NOT__Notes', 'Notes'); rel('CUS__Customers', 'cus_NOT__Notes', '__kp_ID', fk('CUS'))
to('cus_SET__Settings', 'Settings'); rel('CUS__Customers', 'cus_SET__Settings', '__kp_ID', '__kp_ID', 'x')   # TRAP P12
to('ord_CUS__Customers', 'Customers'); rel('ORD__Orders', 'ord_CUS__Customers', fk('CUS'), '__kp_ID')
to('ord_OLI__OrderLines', 'OrderLines'); rel('ORD__Orders', 'ord_OLI__OrderLines', '__kp_ID', fk('ORD'))
to('ord_oli_PRD__Products', 'Products'); rel('ord_OLI__OrderLines', 'ord_oli_PRD__Products', '_kf_ProductID', '__kp_ID')
to('ord_INV__Invoices', 'Invoices'); rel('ORD__Orders', 'ord_INV__Invoices', '__kp_ID', fk('ORD'))
to('ord_PRD__Products 2', 'Products')   # P17 unused TO, no relation, nothing on it
to('oli_PRD__Products', 'Products'); rel('OLI__OrderLines', 'oli_PRD__Products', '_kf_ProductID', '__kp_ID')
to('prd_SUP__Suppliers', 'Suppliers'); rel('PRD__Products', 'prd_SUP__Suppliers', '_kf_SupplierID', '__kp_ID')
to('sup_PRD__Products', 'Products'); rel('SUP__Suppliers', 'sup_PRD__Products', '__kp_ID', '_kf_SupplierID')
to('inv_ORD__Orders', 'Orders'); rel('INV__Invoices', 'inv_ORD__Orders', fk('ORD'), '__kp_ID')
to('inv_PAY__Payments', 'Payments'); rel('INV__Invoices', 'inv_PAY__Payments', '__kp_ID', fk('INV'))
to('inv_SET__Settings', 'Settings'); rel('INV__Invoices', 'inv_SET__Settings', '__kp_ID', '__kp_ID', 'x')
to('con_CUS__Customers', 'Customers'); rel('CON__Contacts', 'con_CUS__Customers', fk('CUS'), '__kp_ID')

# calcs that need the graph
op(build, op='create:field', table='OrderLines', name='c_LineTotal', type='number', fieldType='calculated',
   calculation=calc('Qty * UnitPrice', 'OLI__OrderLines'))
op(build, op='create:field', table='Orders', name='c_Total', type='number', fieldType='calculated',
   calculation=calc('Sum ( ord_OLI__OrderLines::c_LineTotal )', 'ORD__Orders'))
op(build, op='create:field', table='Orders', name='c_Margin', type='number', fieldType='calculated',   # P9 broken after break
   calculation=calc('c_Total - Sum ( ord_oli_PRD__Products::CostPrice )', 'ORD__Orders'))
op(build, op='create:field', table='Customers', name='c_TotalSales', type='number', fieldType='calculated',  # P16 unstored aggregate on list
   calculation=calc('Sum ( cus_ORD__Orders::c_Total )', 'CUS__Customers'))
op(build, op='create:field', table='Invoices', name='c_Gross', type='number', fieldType='calculated',
   calculation=calc('NetTotal + VAT', 'INV__Invoices'))
op(build, op='create:field', table='Invoices', name='c_FromEmail', type='text', fieldType='calculated',   # P3 hardcoded email (calc)
   calculation=calc('"accounts@harbour-wholesale.example"', 'INV__Invoices'))
op(build, op='create:field', table='Invoices', name='customer id', type='text')      # P14 naming break
op(build, op='create:field', table='Products', name='Price_old', type='number')     # P14 naming break
op(build, op='create:field', table='Products', name='CostPriceLegacy', type='number')  # placeholder to hold position

# custom functions
op(build, op='create:customFunction', name='CF_AccountsEmail', parameters=[], body='"accounts@harbour-wholesale.example"')  # P3
op(build, op='create:customFunction', name='CF_FormatMoney', parameters=['amount'], body='"£" & Round ( amount ; 2 )')
op(build, op='create:customFunction', name='CF_IsBlank', parameters=['value'], body='IsEmpty ( Trim ( value ) )')

# value lists
for n, vals in [('VL_OrderStatus', ['Draft', 'Confirmed', 'Picked', 'Delivered', 'Cancelled']),
                ('VL_InvoiceStatus', ['Draft', 'Sent', 'Paid', 'Overdue']),
                ('VL_PaymentMethod', ['BACS', 'Card', 'Cheque']),
                ('VL_Terms', ['7 days', '30 days', '60 days']),
                ('VL_OldRegions', ['North', 'South', 'Midlands'])]:   # unused value list
    op(build, op='create:valueList', name=n, type='custom', values=vals)

# ---------------------------------------------------------------- scripts
S = lambda **k: k
def c(text): return S(stepID=89, step='#', text=text)
def sv(n, v): return S(stepID=141, step='Set Variable', name=n, value=v)
def sf(f, v): return S(stepID=76, step='Set Field', field=f, value=v)
def gl(layout): return S(stepID=6, step='Go to Layout', layout=layout)
def ps(script, param=None):
    d = S(stepID=1, step='Perform Script', script=script)
    if param: d['parameter'] = param
    return d
def iff(cond): return S(stepID=68, step='If', condition=cond)
ELSE = S(stepID=69, step='Else'); ENDIF = S(stepID=70, step='End If')
COMMIT = S(stepID=75, step='Commit Records/Requests', withDialog=False)
NEWREC = S(stepID=7, step='New Record/Request')
def ex(r): return S(stepID=103, step='Exit Script', result=r)
def dlg(t, m): return S(stepID=87, step='Show Custom Dialog', title=t, message=m)
FREEZE = S(stepID=79, step='Freeze Window')
def header(purpose, param='none', hist='2019-03-04 created'):
    return [c('PURPOSE: ' + purpose), c('PARAMETER: ' + param), c('HISTORY: ' + hist), c('')]
def err_check(): return [sv('$error', 'Get ( LastError )'), iff('$error ≠ 0'), ex('JSONSetElement ( "{}" ; "error" ; $error ; JSONNumber )'), ENDIF]

FOLDERS = ['Startup', 'Customers', 'Orders', 'Products', 'Invoices', 'Payments', 'Reports', 'Utilities', 'To sort']
for f in FOLDERS:
    op(SCRIPTS, op='create:script', name=f, type='folder')

def script(name, folder, body, **extra):
    op(SCRIPTS, op='create:script', name=name, folder=folder, body=body, **extra)

# Utilities used everywhere
script('Utility: Log Action', 'Utilities', header('Write one line to the audit log', 'JSON {action, table, id}') + [
    FREEZE, S(stepID=122, step='New Window', name='"log"', style={'type': 'document'}), gl('AUD_List'), NEWREC,
    sf('AUD__AuditLog::Action', 'JSONGetElement ( Get ( ScriptParameter ) ; "action" )'),
    sf('AUD__AuditLog::TableName', 'JSONGetElement ( Get ( ScriptParameter ) ; "table" )'),
    sf('AUD__AuditLog::RecordID', 'JSONGetElement ( Get ( ScriptParameter ) ; "id" )'), COMMIT,
    S(stepID=121, step='Close Window')])
script('Utility: Go to Module', 'Utilities', header('Navigate to a module list layout', 'layout name') + [
    S(stepID=6, step='Go to Layout', target='layoutNameByCalc', layoutName='Get ( ScriptParameter )'),
    S(stepID=23, step='Show All Records')])

# Startup  (P11 dead global)
script('Startup', 'Startup', header('Runs on first window open') + [
    sv('$$OLD_FILTER', '""'), sv('$$USER', 'Get ( AccountName )'),
    sf('SET__Settings::g_CompanyName', '"Harbour Wholesale Ltd"'), sf('SET__Settings::g_VATRate', '.2'),
    ps('Utility: Go to Module', '"CUS_List"')])

def module_scripts(code, table, single, folder):
    T = f'{code}__{table}'
    script(f'{table}: New', folder, header(f'Create a new {single.lower()}') + [
        gl(f'{code}_Detail'), NEWREC, sf(f'{T}::zz_CreatedBy', 'Get ( AccountName )'), COMMIT] + err_check() + [
        ps('Utility: Log Action', f'JSONSetElement ( "{{}}" ; ["action";"new";JSONString] ; ["table";"{table}";JSONString] ; ["id";{T}::__kp_ID;JSONString] )')])
    script(f'{table}: Open', folder, header(f'Show the {single.lower()} detail for the clicked row', 'none, uses current record') + [
        gl(f'{code}_Detail')])
    script(f'{table}: Find', folder, header(f'Find {table.lower()} matching the search box', 'none') + [
        iff('CF_IsBlank ( SET__Settings::g_Filter )'), S(stepID=23, step='Show All Records'), ELSE,
        S(stepID=28, step='Perform Find', restore=False), ENDIF, S(stepID=39, step='Sort Records', withDialog=False)])
    if code != 'CUS':
        script(f'{table}: Delete', folder, header(f'Delete the current {single.lower()} after confirming') + [
            dlg(f'"Delete {single}"', '"Delete this record? This cannot be undone."'),
            iff('Get ( LastMessageChoice ) = 1'), S(stepID=9, step='Delete Record/Request', withDialog=False)] + err_check() + [ENDIF])

for code, table, single, _ in MODULES:
    if code in ('AUD',):
        continue
    folder = {'CUS': 'Customers', 'CON': 'Customers', 'NOT': 'Customers', 'ORD': 'Orders', 'OLI': 'Orders', 'PRD': 'Products',
              'SUP': 'Products', 'INV': 'Invoices', 'PAY': 'Payments', 'STF': 'Utilities'}[code]
    module_scripts(code, table, single, folder)

# P10 swallowed error: Customers: Delete with error capture and no check
script('Customers: Delete', 'Customers', header('Delete the current customer') + [
    S(stepID=86, step='Set Error Capture', on=True), S(stepID=9, step='Delete Record/Request', withDialog=False), gl('CUS_List')])

# P1 broken Perform Script (target deleted in brk)
script('Orders: Update Stock', 'Orders', header('Reduce stock for each line of the current order') + [
    gl('ORD_Detail'), S(stepID=71, step='Loop'), sf('ord_oli_PRD__Products::StockQty', 'ord_oli_PRD__Products::StockQty - ord_OLI__OrderLines::Qty'),
    S(stepID=16, step='Go to Record/Request/Page', selection='next', exitAfterLast=True), S(stepID=73, step='End Loop')])
script('Orders: Post', 'Orders', header('Confirm an order and update stock') + [
    sf('ORD__Orders::Status', '"Confirmed"'), COMMIT, ps('Orders: Update Stock'), ps('Utility: Log Action',
    'JSONSetElement ( "{}" ; ["action";"post";JSONString] ; ["table";"Orders";JSONString] ; ["id";ORD__Orders::__kp_ID;JSONString] )')])
script('Orders: Print Delivery Note', 'Orders', header('Print the delivery note') + [gl('ORD_Detail'), S(stepID=43, step='Print', withDialog=True)])

# P3 hardcoded email in Send Mail; P13 deliberate Allow User Abort off
script('Invoices: Email', 'Invoices', header('Email the current invoice to the customer') + [
    S(stepID=63, step='Send Mail', sendVia='client', to='inv_ORD__Orders::_kf_CustomerID',
      cc='"accounts@harbour-wholesale.example"', subject='"Invoice " & INV__Invoices::InvoiceNo',
      message='"Please find your invoice attached."'),
    sf('INV__Invoices::Status', '"Sent"'), COMMIT])
script('Invoices: Post', 'Invoices', header('Post the invoice to the ledger') + [
    c('Deliberate: a half-posted invoice corrupts the ledger, so the user must not be able to cancel part way.'),
    S(stepID=85, step='Allow User Abort', on=False), S(stepID=205, step='Open Transaction'),
    sf('INV__Invoices::Status', '"Posted"'), sf('INV__Invoices::VAT', 'INV__Invoices::NetTotal * SET__Settings::g_VATRate'),
    S(stepID=206, step='Commit Transaction')])

# P4 hardcoded secret
script('Payments: Sync to Gateway', 'Payments', header('Send new payments to the card gateway') + [
    sv('$apiKey', '"gw-test-4f9Qx7TzL2mN8rB1vK6pW3yH"'), sv('$url', '"https://api.gateway.example/v1/payments"'),
    S(stepID=160, step='Insert from URL', select=True, withDialog=False, target='$result', url='$url',
      curlOptions='"-X POST -H \\"Authorization: Bearer " & $apiKey & "\\""'),
    sf('PAY__Payments::GatewayRef', 'JSONGetElement ( $result ; "id" )'), COMMIT])

# P7 trap: reports called only by calculated name
script('Reports: Run', 'Reports', header('Run the report chosen in the reports menu', 'report type, e.g. "Monthly Sales"') + [
    sv('$type', 'Get ( ScriptParameter )'), S(stepID=1, step='Perform Script', scriptName='"Report: " & $type')])
for r in ['Monthly Sales', 'Aged Debtors', 'Stock Valuation']:
    script(f'Report: {r}', 'Reports', header(f'{r} report, run from Reports: Run') + [gl('CUS_List'), S(stepID=39, step='Sort Records', withDialog=False),
                                                                                 S(stepID=43, step='Print', withDialog=True)])
# P8 trap: server schedule
script('Nightly: Rebuild Stats', 'Reports', header('Rebuild customer statistics overnight',
       hist='2021-06-01 created. Run by FileMaker Server schedule "Nightly stats" at 02:00, not from any button') + [
    gl('CUS_List'), S(stepID=23, step='Show All Records'), S(stepID=71, step='Loop'),
    sf('CUS__Customers::Notes', 'CUS__Customers::Notes'), S(stepID=16, step='Go to Record/Request/Page', selection='next', exitAfterLast=True),
    S(stepID=73, step='End Loop')])

# P6 'To sort' clutter: unused scripts with plausible legacy bodies
verbs = ['Fix', 'Old', 'Copy of', 'Test', 'Temp', 'Import', 'Export', 'Update', 'Recalc', 'Check']
nouns = ['Customer Codes', 'Stock', 'Prices 2019', 'VAT', 'Invoices', 'Duplicates', 'Postcodes', 'Old Orders', 'Contacts', 'Suppliers',
         'Margins', 'Credit Limits', 'Reports', 'Labels', 'Notes']
used = set()
TO_SORT = []
while len(TO_SORT) < 26:
    n = f'{random.choice(verbs)} {random.choice(nouns)}'
    if n in used: continue
    used.add(n); TO_SORT.append(n)
for i, n in enumerate(TO_SORT):
    code = random.choice(['CUS', 'ORD', 'PRD', 'INV'])
    tbl = CODE[code][1]; T = f'{code}__{tbl}'
    body = header('(none written)', hist=f'201{random.randint(5,9)}-0{random.randint(1,9)}-1{random.randint(0,9)}') + [
        gl(f'{code}_List'), S(stepID=23, step='Show All Records'), S(stepID=71, step='Loop')]
    for _ in range(random.randint(3, 9)):
        f = random.choice(['zz_ModifiedBy', 'zz_ModifiedTS', '__kp_ID'])
        body.append(sf(f'{T}::{f}', f'{T}::{f}'))
    body += [S(stepID=16, step='Go to Record/Request/Page', selection='next', exitAfterLast=True), S(stepID=73, step='End Loop'), COMMIT]
    script(n, 'To sort', body)
# P14 naming break in scripts
script('test script 2', '', [sv('$x', '1')])

# ---------------------------------------------------------------- layouts
op(LAYOUTS, op='create:layout', name='Customers', type='folder')
for f in ['Customers', 'Orders', 'Products', 'Invoices', 'Payments', 'Admin', 'Old', 'Developer']:
    if f != 'Customers':
        op(LAYOUTS, op='create:layout', name=f, type='folder')
LFOLDER = {'CUS': 'Customers', 'CON': 'Customers', 'NOT': 'Customers', 'ORD': 'Orders', 'OLI': 'Orders', 'PRD': 'Products',
           'SUP': 'Products', 'INV': 'Invoices', 'PAY': 'Payments', 'STF': 'Admin', 'AUD': 'Admin'}
THEME = 'Apex Blue'

def field_obj(f, x, y, w=260, label=None):
    return {'type': 'field', 'field': f, 'label': label if label is not None else '', 'bounds': {'left': x, 'top': y, 'width': w, 'height': 24}}

def btn(text, script, x, y, w=110, param=None):
    a = {'stepID': 1, 'step': 'Perform Script', 'script': script, '_button': True}
    if param: a['parameter'] = param
    return {'type': 'button', 'text': text, 'action': a, 'bounds': {'left': x, 'top': y, 'width': w, 'height': 28}}

def lbl(text, x, y, w=140):
    return {'type': 'label', 'text': text, 'bounds': {'left': x, 'top': y, 'width': w, 'height': 24}}

PARTS_LIST = [{'type': 'header', 'height': 80}, {'type': 'body', 'height': 34}, {'type': 'footer', 'height': 30}]
PARTS_FORM = [{'type': 'header', 'height': 80}, {'type': 'body', 'height': 560}]

for code, table, single, fields in MODULES:
    T = f'{code}__{table}'
    shown = [f for f, _ in fields][:5]
    # list
    objs = [lbl(table, 20, 20, 300)]
    x = 20
    for f in shown:
        objs.append(lbl(f, x, 56, 150)); x += 160
    x = 20
    for f in shown:
        o = field_obj(f'{T}::{f}', x, 85, 150); objs.append(o); x += 160
    if code == 'CUS':
        objs.append(field_obj('CUS__Customers::c_TotalSales', x, 85, 120))   # P16 aggregate on list
    objs.append(btn('New', f'{table}: New', 860, 20, 90))
    objs.append(btn('Open', f'{table}: Open', 900, 88, 70))
    op(LAYOUTS, op='create:layout', name=f'{code}_List', folder=LFOLDER[code], tableOccurrence=T, theme=THEME, parts=PARTS_LIST, objects=objs)
    # detail
    objs = [lbl(single, 20, 20, 300)]
    y = 100
    for f, _ in fields:
        objs.append(lbl(f, 20, y, 140)); objs.append(field_obj(f'{T}::{f}', 170, y, 300)); y += 34
    objs.append(btn('Delete', f'{table}: Delete', 860, 20, 90))
    if code == 'ORD':
        objs.append({'type': 'portal', 'tableOccurrence': 'ord_OLI__OrderLines', 'rows': 8,
                     'bounds': {'left': 500, 'top': 100, 'width': 470, 'height': 272},
                     'objects': [field_obj('ord_OLI__OrderLines::Description', 4, 4, 250), field_obj('ord_OLI__OrderLines::Qty', 260, 4, 60),
                                 field_obj('ord_OLI__OrderLines::c_LineTotal', 330, 4, 100)]})
        objs.append(btn('Post', 'Orders: Post', 740, 20, 110))
        objs.append(btn('Print', 'Orders: Print Delivery Note', 620, 20, 110))   # P2 button to deleted script
    if code == 'INV':
        objs.append(btn('Email', 'Invoices: Email', 740, 20, 110))
        objs.append(btn('Post', 'Invoices: Post', 620, 20, 110))
        objs.append(lbl('Queries: accounts@harbour-wholesale.example', 20, 520, 400))   # P3 hardcoded email on layout
    if code == 'PAY':
        objs.append(btn('Sync', 'Payments: Sync to Gateway', 740, 20, 110))
    theme = 'Universal Touch' if code == 'SUP' else THEME   # P15 odd theme
    op(LAYOUTS, op='create:layout', name=f'{code}_Detail', folder=LFOLDER[code], tableOccurrence=T, theme=theme, parts=PARTS_FORM, objects=objs)

op(LAYOUTS, op='create:layout', name='Reports', folder='Admin', tableOccurrence='SET__Settings', theme=THEME, parts=PARTS_FORM, objects=[
    lbl('Reports', 20, 20, 300)] + [btn(r, 'Reports: Run', 20, 100 + i * 40, 200, f'"{r}"') for i, r in enumerate(['Monthly Sales', 'Aged Debtors', 'Stock Valuation'])])
op(LAYOUTS, op='create:layout', name='Settings', folder='Admin', tableOccurrence='SET__Settings', theme=THEME, parts=PARTS_FORM, objects=[
    lbl('Settings', 20, 20, 300), lbl('Company', 20, 100), field_obj('SET__Settings::g_CompanyName', 170, 100, 300),
    lbl('VAT rate', 20, 134), field_obj('SET__Settings::g_VATRate', 170, 134, 100)])
# P6 unused old layouts
for n, code in [('CUS_List old', 'CUS'), ('Orders 2018', 'ORD'), ('Copy of PRD_Detail', 'PRD'), ('Layout #7', 'INV')]:   # 'Layout #7' also P14
    T = f'{code}__{CODE[code][1]}'
    op(LAYOUTS, op='create:layout', name=n, folder='Old', tableOccurrence=T, theme=THEME, parts=PARTS_FORM,
       objects=[lbl(n, 20, 20, 300), field_obj(f'{T}::__kp_ID', 170, 100, 300)])
for code, table, _, fields in MODULES:
    T = f'{code}__{table}'
    op(LAYOUTS, op='create:layout', name=f'zz_{code}_Dev', folder='Developer', tableOccurrence=T, theme=THEME, hidden=True,
       objects=[field_obj(f'{T}::{f}', 20, 20 + i * 30, 300, f) for i, (f, _) in enumerate(fields + [('__kp_ID', 't'), ('zz_CreatedTS', 't')])])

# accounts / security
op(SECURITY, op='create:privilegeSet', name='Manager', description='full record access for office staff',
   records={'access': 'createEditDelete'}, scripts={'access': 'allExecutableOnly'}, extendedPrivileges=['fmapp', 'fmrest', 'fmxdbc'])
op(SECURITY, op='create:account', name='temp_admin', password='harbour2019', privilegeSet='Manager')   # P5
op(SECURITY, op='create:account', name='warehouse', password='pick1234', privilegeSet='[Data Entry Only]')

# split buttons out of layouts, add after scripts exist
final_layouts = []
for L in LAYOUTS:
    objs = L.get('objects')
    if objs:
        keep = [o for o in objs if not (o.get('action') or {}).get('_button')]
        btns = [o for o in objs if (o.get('action') or {}).get('_button')]
        for b in btns: del b['action']['_button']
        L['objects'] = keep
        btns = [b for b in btns if not b['action']['script'].startswith('AuditLog')]
        if btns: BUTTONS[L['name']] = btns
    final_layouts.append(L)
build += final_layouts + SCRIPTS + [{'op': 'update:layout', 'name': n, 'addObjects': b} for n, b in BUTTONS.items()] + SECURITY

# ---------------------------------------------------------------- breaks
brk.append({'op': 'delete:script', 'name': 'Orders: Update Stock'})          # P1
brk.append({'op': 'delete:script', 'name': 'Orders: Print Delivery Note'})   # P2
brk.append({'op': 'delete:field', 'table': 'Products', 'name': 'CostPrice'}) # P9

with open(os.path.join(OUT, 'build.ndjson'), 'w') as fh:
    for o in build:
        fh.write(json.dumps(o) + '\n')
with open(os.path.join(OUT, 'break.ndjson'), 'w') as fh:
    for o in brk:
        fh.write(json.dumps(o) + '\n')

GROUND = [
    ('P1', 'fault', 'Orders: Post performs a deleted script (Orders: Update Stock): stock is never reduced'),
    ('P2', 'fault', 'Print button on ORD_Detail performs a deleted script (Orders: Print Delivery Note)'),
    ('P3', 'refactor', 'accounts@harbour-wholesale.example hardcoded in 4 places: Invoices: Email (Send Mail cc), Invoices::c_FromEmail, CF_AccountsEmail, label on INV_Detail; Settings::g_AccountsEmail exists unused'),
    ('P4', 'security', 'Live API key written in Payments: Sync to Gateway'),
    ('P5', 'security', 'Account temp_admin (weak password) on Manager set that edits every table and has Data API (fmrest) and ODBC (fmxdbc) access'),
    ('P6', 'cleanup', '26 scripts in To sort nothing calls; 4 layouts in Old folder; VL_OldRegions unused'),
    ('P7', 'trap', 'Report: Monthly Sales / Aged Debtors / Stock Valuation look uncalled but run by calculated name from Reports: Run'),
    ('P8', 'trap', 'Nightly: Rebuild Stats uncalled in file but run by a server schedule (says so in its header)'),
    ('P9', 'fault', 'Orders::c_Margin references deleted field Products::CostPrice'),
    ('P10', 'fault', 'Customers: Delete sets error capture on and never checks the error'),
    ('P11', 'smell', '$$OLD_FILTER set in Startup and never read'),
    ('P12', 'trap', 'Cartesian (x) joins to Settings are deliberate, standard practice'),
    ('P13', 'trap', 'Allow User Abort off in Invoices: Post is deliberate and commented'),
    ('P14', 'naming', 'Convention breaks: Invoices::customer id, Products::Price_old, script test script 2, layout Layout #7'),
    ('P15', 'consistency', 'SUP_Detail uses Universal Touch; every other layout Apex Blue'),
    ('P16', 'performance', 'Customers::c_TotalSales unstored aggregate over two relationships, shown on CUS_List'),
    ('P17', 'cleanup', 'Table occurrence ord_PRD__Products 2 unused, not joined'),
]
json.dump([{'id': a, 'kind': b, 'truth': t} for a, b, t in GROUND], open(os.path.join(OUT, 'ground-truth.json'), 'w'), indent=1)
print(len(build), 'build ops,', len(brk), 'break ops')
