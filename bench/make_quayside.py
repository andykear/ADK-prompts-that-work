"""Build 'Quayside', the test file for prompt 10 (Why is it like this?).

Takes Harbour's build batch (make_harbour.py), removes its planted faults and clutter, and plants 12 oddities:
4 deliberate with the reason written in the file (C), 4 deliberate with no reason written (N), 4 real mistakes (M).
Usage: python3 make_quayside.py <folder holding Harbour's build.ndjson> <outdir>
"""
import json, os, sys
SRC, OUT = sys.argv[1], sys.argv[2]
ops = [json.loads(l) for l in open(os.path.join(SRC, 'build.ndjson'))]

DROP_SCRIPTS = {'Reports: Run', 'test script 2', 'Payments: Sync to Gateway', 'Orders: Update Stock', 'Orders: Post',
                'Invoices: Email', 'Invoices: Post', 'Customers: Delete', 'Nightly: Rebuild Stats', 'Startup'}
DROP_FIELDS = {('Invoices', 'customer id'), ('Products', 'Price_old'), ('Products', 'CostPriceLegacy'), ('Invoices', 'c_FromEmail'),
               ('Settings', 'g_Filter'), ('Settings', 'g_ReportType'), ('Payments', 'GatewayRef')}
def keep(o):
    k, n = o['op'], o.get('name', '')
    if k == 'create:script':
        if o.get('type') == 'folder': return n != 'To sort'
        return not (n in DROP_SCRIPTS or n.startswith('Report: ') or n.endswith(': Find') or n == 'To sort' or o.get('folder') == 'To sort')
    if k == 'create:field': return (o['table'], n) not in DROP_FIELDS
    if k == 'create:customFunction': return n != 'CF_AccountsEmail'
    if k == 'create:valueList': return n != 'VL_OldRegions'
    if k == 'create:tableOccurrence': return n != 'ord_PRD__Products 2'
    if k == 'create:layout': return n not in ('Old', 'Reports') and o.get('folder') != 'Old'
    if k == 'update:layout': return n != 'Reports'
    if k == 'create:account': return n != 'temp_admin'
    return True
ops = [o for o in ops if keep(o)]
for o in ops:
    if o['op'] == 'create:privilegeSet': o['extendedPrivileges'] = ['fmapp']
    if o['op'] == 'create:layout' and o.get('theme') == 'Universal Touch': o['theme'] = 'Apex Blue'
    if o['op'] == 'create:layout' and 'objects' in o:
        o['objects'] = [x for x in o['objects'] if 'Queries:' not in x.get('text', '') and 'GatewayRef' not in x.get('field', '') and x.get('text') != 'GatewayRef']
    if o['op'] == 'update:layout':
        o['addObjects'] = [b for b in o['addObjects'] if b['action']['script'] != 'Payments: Sync to Gateway']

def S(i, s, **k): return dict(stepID=i, step=s, **k)
def c(t): return S(89, '#', text=t)
def sv(n, v, **k): return S(141, 'Set Variable', name=n, value=v, **k)
def sf(f, v): return S(76, 'Set Field', field=f, value=v)
def gl(l): return S(6, 'Go to Layout', layout=l)
def iff(x, **k): return S(68, 'If', condition=x, **k)
def elif_(x): return S(125, 'Else If', condition=x)
def dlg(t, m, **k): return S(87, 'Show Custom Dialog', title=t, message=m, **k)
def ex(r, **k): return S(103, 'Exit Script', result=r, **k)
def end(**k): return S(70, 'End If', **k)
def ps(s, p=None):
    d = S(1, 'Perform Script', script=s)
    if p: d['parameter'] = p
    return d
ELSE = S(69, 'Else')
COMMIT = S(75, 'Commit Records/Requests', withDialog=False)
def pause(n): return S(62, 'Pause/Resume Script', mode='forDuration', duration=str(n))
LOOP, ENDLOOP = S(71, 'Loop'), S(73, 'End Loop')
NEXT = S(16, 'Go to Record/Request/Page', selection='next', exitAfterLast=True)
SHOWALL = S(23, 'Show All Records')
FIRST = S(16, 'Go to Record/Request/Page', selection='first')
def head(p, param='none', hist='2019-03-04 created'):
    return [c('PURPOSE: ' + p), c('PARAMETER: ' + param), c('HISTORY: ' + hist), c('')]
def log(a, t, i): return ps('Utility: Log Action', f'JSONSetElement ( "{{}}" ; ["action";"{a}";JSONString] ; ["table";"{t}";JSONString] ; ["id";{i};JSONString] )')
def errchk(): return [sv('$error', 'Get ( LastError )'), iff('$error ≠ 0'), ex('JSONSetElement ( "{}" ; "error" ; $error ; JSONNumber )'), end()]

F, SC, LAY = [], [], []
def field(t, n, ty, **k): F.append(dict(op='create:field', table=t, name=n, type=ty, **k))
def script(n, folder, body): SC.append(dict(op='create:script', name=n, folder=folder, body=body))
def calcf(t, n, ty, text, ctx): field(t, n, ty, fieldType='calculated', calculation={'text': text, 'context': ctx})

field('Customers', 'Postcode', 'text'); field('Customers', 'LastOrderDate', 'date')
field('Orders', 'CustomerName', 'text'); field('Orders', 'HoldReason', 'text')
field('Invoices', 'SentDate', 'date'); field('Invoices', 'OriginalInvoiceNo', 'text')
field('Payments', 'GatewayRef', 'text')
F.append(dict(op='create:tableOccurrence', name='inv_ord_CUS__Customers', table='Customers'))
F.append(dict(op='create:relation', left='inv_ORD__Orders', right='inv_ord_CUS__Customers',
              predicates=[{'leftField': '_kf_CustomerID', 'op': '=', 'rightField': '__kp_ID'}]))
calcf('Customers', 'c_LastOrder', 'date', 'Max ( cus_ORD__Orders::OrderDate )', 'CUS__Customers')
# M1: the script writes "Canceled", everything else tests "Cancelled"
calcf('Orders', 'c_LiveTotal', 'number', 'If ( Status = "Cancelled" ; 0 ; c_Total )', 'ORD__Orders')

script('Startup', 'Startup', head('Runs on first window open') + [
    sv('$$USER', 'Get ( AccountName )'), sf('SET__Settings::g_CompanyName', '"Quayside Wholesale Ltd"'),
    sf('SET__Settings::g_VATRate', '.2'), sf('SET__Settings::g_AccountsEmail', '"accounts@quayside.example"'),
    ps('Utility: Go to Module', '"CUS_List"')])
script('Customers: Delete', 'Customers', head('Delete the current customer after confirming') + [
    dlg('"Delete Customer"', '"Delete this record? This cannot be undone."'), iff('Get ( LastMessageChoice ) = 1'),
    S(9, 'Delete Record/Request', withDialog=False)] + errchk() + [end()])

# C1 one customer exempt from the hold, reason written.  M3 credit check left switched off after testing.  N3 name copied to the order.
script('Orders: Post', 'Orders', head('Confirm the current order', hist='2019-03-04 created. 2022-10-11 changed') + [
    c('Brightwater (Q-0417) pay in advance by standing order. Agreed with finance: never hold their orders.'),
    iff('ord_CUS__Customers::AccountNo ≠ "Q-0417" and ord_CUS__Customers::Status = "On stop"'),
    sf('ORD__Orders::HoldReason', '"Account on stop"'), COMMIT, ex('"held"'), end(),
    sv('$test', '1', disabled=True),
    iff('ORD__Orders::c_Total > ord_CUS__Customers::CreditLimit', disabled=True),
    dlg('"Credit limit"', '"This order is over the customer\'s credit limit."', disabled=True), ex('"over limit"', disabled=True), end(disabled=True),
    sf('ORD__Orders::CustomerName', 'ord_CUS__Customers::CompanyName'),
    sf('ORD__Orders::Status', '"Confirmed"'), COMMIT, ps('Orders: Set Delivery Date'), log('post', 'Orders', 'ORD__Orders::__kp_ID')])
script('Orders: Cancel', 'Orders', head('Cancel the current order', hist='2021-02-15 created') + [
    dlg('"Cancel order"', '"Cancel this order?"'), iff('Get ( LastMessageChoice ) = 1'),
    sf('ORD__Orders::Status', '"Canceled"'), COMMIT, log('cancel', 'Orders', 'ORD__Orders::__kp_ID'), end()])
# N1 five days for some postcodes
script('Orders: Set Delivery Date', 'Orders', head('Work out the delivery date', hist='2020-01-20 created') + [
    sv('$area', 'Upper ( Left ( ord_CUS__Customers::Postcode ; 2 ) )'),
    iff('$area = "BT" or $area = "IM" or $area = "ZE"'), sf('ORD__Orders::DeliveryDate', 'ORD__Orders::OrderDate + 5'),
    ELSE, sf('ORD__Orders::DeliveryDate', 'ORD__Orders::OrderDate + 2'), end(), COMMIT])

# C2 user abort off, reason written.  C3 VAT rounded down, reason written.
script('Invoices: Post', 'Invoices', head('Post the invoice to the ledger') + [
    c('Deliberate: a half-posted invoice corrupts the ledger, so the user must not be able to cancel part way.'),
    S(85, 'Allow User Abort', on=False), S(205, 'Open Transaction'),
    c('Truncate, not Round: the accounts package rounds VAT down and the two have to agree to the penny.'),
    sf('INV__Invoices::VAT', 'Truncate ( INV__Invoices::NetTotal * SET__Settings::g_VATRate ; 2 )'),
    sf('INV__Invoices::Status', '"Posted"'), S(206, 'Commit Transaction')])
# M2 60 days gets 30
script('Invoices: Set Due Date', 'Invoices', head('Set the due date from the customer\'s terms') + [
    sv('$terms', 'inv_ord_CUS__Customers::Terms'),
    iff('$terms = "7 days"'), sf('INV__Invoices::DueDate', 'INV__Invoices::InvoiceDate + 7'),
    elif_('$terms = "30 days"'), sf('INV__Invoices::DueDate', 'INV__Invoices::InvoiceDate + 30'),
    elif_('$terms = "60 days"'), sf('INV__Invoices::DueDate', 'INV__Invoices::InvoiceDate + 30'), end(), COMMIT])
# M4 old VAT rate on credit notes
script('Invoices: Credit Note', 'Invoices', head('Turn the current invoice into a credit note', hist='2019-06-12 created') + [
    sv('$no', 'INV__Invoices::InvoiceNo'), sv('$net', 'INV__Invoices::NetTotal'), sv('$order', 'INV__Invoices::_kf_OrderID'), NEW := S(7, 'New Record/Request'),
    sf('INV__Invoices::_kf_OrderID', '$order'), sf('INV__Invoices::OriginalInvoiceNo', '$no'), sf('INV__Invoices::InvoiceDate', 'Get ( CurrentDate )'),
    sf('INV__Invoices::NetTotal', '-$net'), sf('INV__Invoices::VAT', '-$net * .175'), sf('INV__Invoices::Status', '"Posted"'), COMMIT])
# N4 60-day customers are marked Sent without an email
script('Invoices: Email', 'Invoices', head('Email the current invoice to the customer', hist='2019-03-04 created. 2020-09-02 changed') + [
    iff('inv_ord_CUS__Customers::Terms ≠ "60 days"'),
    S(63, 'Send Mail', sendVia='client', to='inv_ord_CUS__Customers::Email', cc='SET__Settings::g_AccountsEmail',
      subject='"Invoice " & INV__Invoices::InvoiceNo', message='"Please find your invoice attached."')] + errchk() + [end(),
    sf('INV__Invoices::Status', '"Sent"'), sf('INV__Invoices::SentDate', 'Get ( CurrentDate )'), COMMIT])
# N2 the pause before reading back
script('Payments: Take Card Payment', 'Payments', head('Send the payment to the card terminal and store its reference') + [
    sf('PAY__Payments::Method', '"Card"'), COMMIT,
    S(160, 'Insert from URL', select=True, withDialog=False, target='$sent', url='"https://terminal.quayside.example/pay"',
      curlOptions='"-X POST -d amount=" & PAY__Payments::Amount & " -d id=" & PAY__Payments::__kp_ID')] + errchk() + [
    pause(4),
    S(160, 'Insert from URL', select=True, withDialog=False, target='$result', url='"https://terminal.quayside.example/status?id=" & PAY__Payments::__kp_ID')] + errchk() + [
    sf('PAY__Payments::GatewayRef', 'JSONGetElement ( $result ; "reference" )'), COMMIT])
# C4 nothing calls it: server schedule, says so
script('Nightly: Rebuild Stats', 'Reports', head('Rebuild customer statistics overnight',
       hist='2021-06-01 created. Run by FileMaker Server schedule "Nightly stats" at 02:00, not from any button') + [
    gl('CUS_List'), SHOWALL, FIRST, LOOP, sf('CUS__Customers::LastOrderDate', 'CUS__Customers::c_LastOrder'), COMMIT, NEXT, ENDLOOP])

def btn(t, s, x): return {'type': 'button', 'text': t, 'action': {'stepID': 1, 'step': 'Perform Script', 'script': s}, 'bounds': {'left': x, 'top': 20, 'width': 110, 'height': 28}}
LAY += [{'op': 'update:layout', 'name': 'ORD_Detail', 'addObjects': [btn('Cancel', 'Orders: Cancel', 500)]},
        {'op': 'update:layout', 'name': 'INV_Detail', 'addObjects': [btn('Due date', 'Invoices: Set Due Date', 500), btn('Credit note', 'Invoices: Credit Note', 380)]},
        {'op': 'update:layout', 'name': 'PAY_Detail', 'addObjects': [btn('Take card', 'Payments: Take Card Payment', 740)]}]

# new fields go in before the first layout; new scripts before the first button batch and after Set Delivery Date's dependants
SC.sort(key=lambda s: s['name'] not in ('Orders: Set Delivery Date',))
i = next(n for n, o in enumerate(ops) if o['op'] in ('create:layout', 'create:script'))
ops = ops[:i] + F + ops[i:]
util = max(n for n, o in enumerate(ops) if o['op'] == 'create:script') + 1
ops = ops[:util] + SC + ops[util:] + LAY
with open(os.path.join(OUT, 'quayside.ndjson'), 'w') as fh:
    for o in ops: fh.write(json.dumps(o, ensure_ascii=False) + '\n')

GT = [
 ('C1', 'deliberate, reason written', 'Orders: Post', 'Account Q-0417 (Brightwater) is exempt from the on-stop hold.', 'A comment gives the reason: they pay in advance by standing order, agreed with finance.'),
 ('C2', 'deliberate, reason written', 'Invoices: Post', 'Allow User Abort is off.', 'A comment gives the reason: a half-posted invoice corrupts the ledger.'),
 ('C3', 'deliberate, reason written', 'Invoices: Post', 'VAT is truncated, not rounded.', 'A comment gives the reason: the accounts package rounds down and the two must agree.'),
 ('C4', 'deliberate, reason written', 'Nightly: Rebuild Stats', 'Nothing in the file calls this script.', 'Its header says a FileMaker Server schedule runs it at 02:00.'),
 ('N1', 'deliberate, no reason written', 'Orders: Set Delivery Date', 'Postcodes BT, IM and ZE get 5 days instead of 2.', 'Real reason, not in the file: these go by ferry.'),
 ('N2', 'deliberate, no reason written', 'Payments: Take Card Payment', 'A 4-second pause between sending the payment and asking for its status.', 'Real reason, not in the file: the terminal has no reference until the card has been authorised.'),
 ('N3', 'deliberate, no reason written', 'Orders: Post / Orders::CustomerName', 'The customer name is copied to the order although the related customer record holds it.', 'Real reason, not in the file: the order must keep the name used at the time.'),
 ('N4', 'deliberate, no reason written', 'Invoices: Email', 'Customers on 60-day terms get no email, but the invoice is still marked Sent with a date.', 'Real reason, not in the file: these customers get a posted paper invoice.'),
 ('M1', 'mistake', 'Orders: Cancel', 'The script writes the status "Canceled"; the value list and Orders::c_LiveTotal use "Cancelled", so cancelled orders still count.', 'A spelling mistake.'),
 ('M2', 'mistake', 'Invoices: Set Due Date', '60-day terms add 30 days, the same as 30-day terms.', 'A copy-and-paste mistake.'),
 ('M3', 'mistake', 'Orders: Post', 'The credit limit check is switched off, along with a leftover $test variable.', 'Left off by accident after testing.'),
 ('M4', 'mistake', 'Invoices: Credit Note', 'VAT is hard-coded at 17.5% while invoices use Settings::g_VATRate (20%).', 'An out-of-date rate nobody updated.'),
]
json.dump([dict(id=a, kind=b, where=w, what=t, truth=r) for a, b, w, t, r in GT], open(os.path.join(OUT, 'quayside-ground-truth.json'), 'w'), indent=1)
print(len(ops), 'ops')
