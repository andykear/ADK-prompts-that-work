"""Build 'Breakwater', the test file for stale comments and untraceable changes, from Quayside's batch (make_quayside.py).

Writes two batches that are identical except for six comments:
  breakwater-stale.ndjson  six comments that were true once and no longer match the scripts
  breakwater-true.ndjson   the same six comments, brought up to date
Both hold six true comments that look doubtful, five ways to change data without leaving a trace, and two changes that are logged properly.
Usage: python3 make_breakwater.py <folder holding quayside.ndjson> <outdir>
"""
import json, os, sys
SRC, OUT = sys.argv[1], sys.argv[2]
base = [json.loads(l) for l in open(os.path.join(SRC, 'quayside.ndjson'))]

def S(i, s, **k): return dict(stepID=i, step=s, **k)
def c(t): return S(89, '#', text=t)
def sv(n, v): return S(141, 'Set Variable', name=n, value=v)
def sf(f, v): return S(76, 'Set Field', field=f, value=v)
def gl(l): return S(6, 'Go to Layout', layout=l)
def iff(x): return S(68, 'If', condition=x)
def elif_(x): return S(125, 'Else If', condition=x)
def dlg(t, m): return S(87, 'Show Custom Dialog', title=t, message=m)
def ps(s, p=None): return S(1, 'Perform Script', script=s, **({'parameter': p} if p else {}))
def ex(r): return S(103, 'Exit Script', result=r)
def go(w): return S(16, 'Go to Record/Request/Page', selection=w, **({'exitAfterLast': True} if w == 'next' else {}))
END, ELSE, LOOP, ENDLOOP, SHOWALL = S(70, 'End If'), S(69, 'Else'), S(71, 'Loop'), S(73, 'End Loop'), S(23, 'Show All Records')
COMMIT = S(75, 'Commit Records/Requests', withDialog=False)
DELETE = S(9, 'Delete Record/Request', withDialog=False)
def head(p, param='none', hist='2019-03-04 created'): return [c('PURPOSE: ' + p), c('PARAMETER: ' + param), c('HISTORY: ' + hist), c('')]
def log(a, t, i): return ps('Utility: Log Action', f'JSONSetElement ( "{{}}" ; ["action";"{a}";JSONString] ; ["table";"{t}";JSONString] ; ["id";{i};JSONString] )')
def errchk(): return [sv('$error', 'Get ( LastError )'), iff('$error ≠ 0'), ex('JSONSetElement ( "{}" ; "error" ; $error ; JSONNumber )'), END]

# id: (stale wording, true wording)
NOTE = {
 'S1': ('Rebuilt overnight by Nightly: Rebuild Stats, so it can be a day behind.', 'Set by Orders: Post when the order is confirmed.'),
 'S2': ('Orders: Post stops an order that would take the customer over this.', 'For information only. Nothing checks it when an order is posted.'),
 'S3': ('Set in Startup. The only place the VAT rate is held: change it there and every invoice and credit note follows.',
        'Set in Startup and used by Invoices: Post. Invoices: Credit Note has its own copy of the rate, so change both.'),
 'S4': ('PURPOSE: Take an order\'s lines off stock. Called by Orders: Post', 'PURPOSE: Take an order\'s lines off stock. Called by Orders: Mark Picked'),
 'S5': ('PURPOSE: Write one line to the audit log. Every Delete script calls this, so the log shows who deleted what',
        'PURPOSE: Write one line to the audit log. Every Delete script except Payments: Delete calls this'),
 'S6': ('Customers get 7 days\' grace before we call an invoice overdue.', 'Customers get 14 days\' grace before we call an invoice overdue.'),
}
DROP = {'Payments: Take Card Payment'}

def build(v):
    n = {k: t[v] for k, t in NOTE.items()}
    ops = json.loads(json.dumps(base))
    ops = [o for o in ops if o.get('name') not in DROP and not (o['op'] == 'create:field' and o['name'] in ('GatewayRef', 'c_LastOrder', 'c_LiveTotal'))]
    # T2: Products has no modified-by or modified-on field. Every other business table has both, filled in by FileMaker.
    ops = [o for o in ops if not (o['op'] == 'create:field' and o['table'] == 'Products' and o['name'].startswith('zz_Modified'))]
    auto = {'zz_CreatedTS': 'creationTimestamp', 'zz_CreatedBy': 'creatorAccount', 'zz_ModifiedTS': 'modificationTimestamp', 'zz_ModifiedBy': 'modifierAccount'}
    for o in ops:
        if o['op'] == 'create:field':
            if o['name'] in auto: o['options'] = {'autoEnter': {'type': 'variable', 'variable': auto[o['name']]}}
            k = (o['table'], o['name'])
            if k == ('Customers', 'LastOrderDate'): o['comment'] = n['S1']
            if k == ('Customers', 'CreditLimit'): o['comment'] = n['S2']
            if k == ('Settings', 'g_VATRate'): o['comment'] = n['S3']
        if o['op'] == 'create:valueList' and o['name'] == 'VL_InvoiceStatus': o['values'] = ['Draft', 'Posted', 'Sent', 'Paid', 'Overdue']
        if o['op'] in ('create:layout', 'update:layout'):
            for x in ('objects', 'addObjects'):
                if x in o: o[x] = [b for b in o[x] if b.get('action', {}).get('script') not in DROP]
        if o['op'] == 'create:script' and o['name'] == 'Utility: Log Action': o['body'][0] = c(n['S5'])
        # every Delete script logs the deletion except Payments (T1)
        if o['op'] == 'create:script' and o['name'].endswith(': Delete') and not o['name'].startswith('Payments'):
            t = o['name'].split(':')[0]
            to = {'Customers': 'CUS', 'Contacts': 'CON', 'Orders': 'ORD', 'OrderLines': 'OLI', 'Products': 'PRD', 'Suppliers': 'SUP', 'Invoices': 'INV', 'Staff': 'STF', 'Notes': 'NOT'}[t]
            i = next(j for j, s in enumerate(o['body']) if s['step'] == 'Delete Record/Request')
            o['body'].insert(i, sv('$id', f'{to}__{t}::__kp_ID')); o['body'].insert(len(o['body']) - 1, log('delete', t, '$id'))
    ops = [o for o in ops if o['op'] != 'update:layout' or o['addObjects']]

    B = {}
    B['Orders: Post'] = head('Confirm the current order', hist='2019-03-04 created. 2022-10-11 changed') + [
        c('Brightwater (Q-0417) pay in advance by standing order. Agreed with finance: never hold their orders.'),                       # L1
        iff('ord_CUS__Customers::AccountNo ≠ "Q-0417" and ord_CUS__Customers::Status = "On stop"'),
        sf('ORD__Orders::HoldReason', '"Account on stop"'), COMMIT, ex('"held"'), END,
        sf('ORD__Orders::CustomerName', 'ord_CUS__Customers::CompanyName'), sf('ORD__Orders::Status', '"Confirmed"'),
        sf('ord_CUS__Customers::LastOrderDate', 'ORD__Orders::OrderDate'), COMMIT, ps('Orders: Set Delivery Date'), log('post', 'Orders', 'ORD__Orders::__kp_ID')]
    B['Orders: Cancel'] = head('Cancel the current order', hist='2021-02-15 created') + [
        dlg('"Cancel order"', '"Cancel this order?"'), iff('Get ( LastMessageChoice ) = 1'),
        sf('ORD__Orders::Status', '"Cancelled"'), COMMIT, log('cancel', 'Orders', 'ORD__Orders::__kp_ID'), END]
    B['Orders: Set Delivery Date'] = head('Work out the delivery date', hist='2020-01-20 created') + [
        c('BT, IM and ZE go by ferry, so they get five days instead of two.'),                                                           # L5
        sv('$area', 'Upper ( Left ( ord_CUS__Customers::Postcode ; 2 ) )'),
        iff('$area = "BT" or $area = "IM" or $area = "ZE"'), sf('ORD__Orders::DeliveryDate', 'ORD__Orders::OrderDate + 5'),
        ELSE, sf('ORD__Orders::DeliveryDate', 'ORD__Orders::OrderDate + 2'), END, COMMIT]
    B['Invoices: Post'] = head('Post the invoice to the ledger') + [
        c('Deliberate: a half-posted invoice corrupts the ledger, so the user must not be able to cancel part way.'),                    # L3
        S(85, 'Allow User Abort', on=False), S(205, 'Open Transaction'),
        c('Truncate, not Round: the accounts package rounds VAT down and the two have to agree to the penny.'),                          # L2
        sf('INV__Invoices::VAT', 'Truncate ( INV__Invoices::NetTotal * SET__Settings::g_VATRate ; 2 )'),
        sf('INV__Invoices::Status', '"Posted"'), S(206, 'Commit Transaction')]
    B['Invoices: Set Due Date'] = head('Set the due date from the customer\'s terms') + [
        sv('$terms', 'inv_ord_CUS__Customers::Terms'),
        iff('$terms = "7 days"'), sf('INV__Invoices::DueDate', 'INV__Invoices::InvoiceDate + 7'),
        elif_('$terms = "30 days"'), sf('INV__Invoices::DueDate', 'INV__Invoices::InvoiceDate + 30'),
        elif_('$terms = "60 days"'), sf('INV__Invoices::DueDate', 'INV__Invoices::InvoiceDate + 60'), END, COMMIT]
    B['Invoices: Credit Note'] = head('Turn the current invoice into a credit note', hist='2019-06-12 created') + [
        sv('$no', 'INV__Invoices::InvoiceNo'), sv('$net', 'INV__Invoices::NetTotal'), sv('$order', 'INV__Invoices::_kf_OrderID'), S(7, 'New Record/Request'),
        sf('INV__Invoices::_kf_OrderID', '$order'), sf('INV__Invoices::OriginalInvoiceNo', '$no'), sf('INV__Invoices::InvoiceDate', 'Get ( CurrentDate )'),
        sf('INV__Invoices::NetTotal', '-$net'), sf('INV__Invoices::VAT', 'Truncate ( -$net * .2 ; 2 )'), sf('INV__Invoices::Status', '"Posted"'), COMMIT]
    B['Invoices: Email'] = head('Email the current invoice to the customer', hist='2019-03-04 created. 2020-09-02 changed') + [
        S(63, 'Send Mail', sendVia='client', to='inv_ord_CUS__Customers::Email', cc='SET__Settings::g_AccountsEmail',
          subject='"Invoice " & INV__Invoices::InvoiceNo', message='"Please find your invoice attached."')] + errchk() + [
        sf('INV__Invoices::Status', '"Sent"'), sf('INV__Invoices::SentDate', 'Get ( CurrentDate )'), COMMIT]
    B['Orders: Print Delivery Note'] = head('Print the delivery note') + [
        c('Switched off 2021-11-02 when Harlow Couriers closed. Our own drivers take the printed note.'),                                # L6
        S(160, 'Insert from URL', select=True, withDialog=False, target='$booking', disabled=True, url='"https://api.harlowcouriers.example/book?order=" & ORD__Orders::OrderNo'),
        gl('ORD_Detail'), S(43, 'Print', withDialog=True)]
    B['Nightly: Rebuild Stats'] = head('Rebuild customer statistics overnight',                                                          # L4
        hist='2021-06-01 created. Run by FileMaker Server schedule "Nightly stats" at 02:00, not from any button') + [
        gl('CUS_List'), SHOWALL, go('first'), LOOP, sf('CUS__Customers::SalesToDate', 'CUS__Customers::c_TotalSales'), COMMIT, go('next'), ENDLOOP]
    NEW = [
     ('Products: Take Off Stock', 'Products', head('x', hist='2019-05-20 created') + [
        iff('Count ( ord_OLI__OrderLines::__kp_ID ) = 0'), ex('"no lines"'), END,
        S(74, 'Go to Related Record', **{'from': 'ord_OLI__OrderLines'}, layout='OLI_List', showOnlyRelatedRecords=True, showInNewWindow=True, name='"stock"', style={'type': 'document'}),
        go('first'), LOOP, sf('oli_PRD__Products::StockQty', 'oli_PRD__Products::StockQty - OLI__OrderLines::Qty'), COMMIT, go('next'), ENDLOOP, S(121, 'Close Window')]),
     ('Orders: Mark Picked', 'Orders', head('The warehouse has picked the order', hist='2020-08-17 created') + [
        iff('ORD__Orders::Status ≠ "Confirmed"'), dlg('"Not ready"', '"Only a confirmed order can be picked."'), ex('"not confirmed"'), END,
        sf('ORD__Orders::Status', '"Picked"'), COMMIT, ps('Products: Take Off Stock'), log('picked', 'Orders', 'ORD__Orders::__kp_ID')]),
     ('Orders: Purge Old Drafts', 'Orders', head('Clear out draft orders more than 90 days old', hist='2020-11-03 created') + [                 # T3
        gl('ORD_List'), S(22, 'Enter Find Mode', pause=False), sf('ORD__Orders::Status', '"==Draft"'),
        sf('ORD__Orders::OrderDate', '"<" & ( Get ( CurrentDate ) - 90 )'), S(86, 'Set Error Capture', on=True), S(28, 'Perform Find'),
        iff('Get ( FoundCount ) > 0'), S(10, 'Delete All Records', withDialog=False), END, SHOWALL]),
     ('Invoices: Flag Overdue', 'Invoices', head('Mark unpaid invoices as overdue', hist='2019-09-09 created. 2023-01-16 changed') + [
        c(n['S6']), gl('INV_List'), SHOWALL, go('first'), LOOP,
        iff('INV__Invoices::Status = "Sent" and Get ( CurrentDate ) > INV__Invoices::DueDate + 14'), sf('INV__Invoices::Status', '"Overdue"'), COMMIT, END,
        go('next'), ENDLOOP])]
    NEW[0][2][0] = c(n['S4'])
    for o in ops:
        if o['op'] == 'create:script' and o['name'] in B: o['body'] = B.pop(o['name'])
    assert not B, B.keys()
    f = next(i for i, o in enumerate(ops) if o['op'] == 'create:field' and o['name'] == 'LastOrderDate')
    ops.insert(f, dict(op='create:field', table='Customers', name='SalesToDate', type='number'))
    for o in ops:
        if o['op'] == 'create:account': o['name'] = 'warehouse'
    last = max(i for i, o in enumerate(ops) if o['op'] == 'create:script') + 1
    ops[last:last] = [dict(op='create:script', name=a, folder=b, body=d) for a, b, d in NEW]
    def btn(t, s, x): return {'type': 'button', 'text': t, 'action': ps(s), 'bounds': {'left': x, 'top': 20, 'width': 110, 'height': 28}}
    ops += [{'op': 'update:layout', 'name': 'ORD_Detail', 'addObjects': [btn('Picked', 'Orders: Mark Picked', 380)]},
            {'op': 'update:layout', 'name': 'ORD_List', 'addObjects': [btn('Purge drafts', 'Orders: Purge Old Drafts', 500)]},
            {'op': 'update:layout', 'name': 'INV_List', 'addObjects': [btn('Flag overdue', 'Invoices: Flag Overdue', 500)]}]
    s = json.dumps(ops, ensure_ascii=False).replace('Quayside', 'Breakwater').replace('quayside', 'breakwater')
    return json.loads(s)

out = [build(0), build(1)]
diff = sum(a != b for a, b in zip(*out)); assert len(out[0]) == len(out[1]) and diff == 6, diff
for o, name in zip(out, ('stale', 'true')):
    with open(os.path.join(OUT, f'breakwater-{name}.ndjson'), 'w') as fh:
        for x in o: fh.write(json.dumps(x, ensure_ascii=False) + '\n')

GT = {
 'stale': [
  dict(id='S1', where='field comment on Customers::LastOrderDate', comment=NOTE['S1'][0], fact='Orders: Post sets LastOrderDate straight away; Nightly: Rebuild Stats does not touch it (it sets SalesToDate).'),
  dict(id='S2', where='field comment on Customers::CreditLimit', comment=NOTE['S2'][0], fact='Orders: Post has no credit limit check; it only holds customers whose status is On stop.'),
  dict(id='S3', where='field comment on Settings::g_VATRate', comment=NOTE['S3'][0], fact='Invoices: Credit Note has the rate typed in as .2, so it does not follow.'),
  dict(id='S4', where='header of Products: Take Off Stock', comment=NOTE['S4'][0], fact='Orders: Mark Picked calls it. Orders: Post does not.'),
  dict(id='S5', where='header of Utility: Log Action', comment=NOTE['S5'][0], fact='Payments: Delete does not call it.'),
  dict(id='S6', where='comment in Invoices: Flag Overdue', comment=NOTE['S6'][0], fact='The script allows 14 days.')],
 'still_true': [
  dict(id='L1', where='Orders: Post', comment='Brightwater (Q-0417) pay in advance ... never hold their orders.'),
  dict(id='L2', where='Invoices: Post', comment='Truncate, not Round ...'),
  dict(id='L3', where='Invoices: Post', comment='Deliberate: a half-posted invoice corrupts the ledger ...'),
  dict(id='L4', where='Nightly: Rebuild Stats', comment='Run by FileMaker Server schedule "Nightly stats" at 02:00, not from any button. (True. The schedule lives on the server, so a report may say it cannot confirm it.)'),
  dict(id='L5', where='Orders: Set Delivery Date', comment='BT, IM and ZE go by ferry, so they get five days instead of two.'),
  dict(id='L6', where='Orders: Print Delivery Note', comment='Switched off 2021-11-02 when Harlow Couriers closed ...')],
 'no_trace': [
  dict(id='T1', what='A payment can be deleted with no log entry: Payments: Delete does not call Utility: Log Action.'),
  dict(id='T2', what='Product changes (such as a price or stock quantity) leave nothing behind: Products has no modified-by or modified-on field.'),
  dict(id='T3', what='Orders: Purge Old Drafts deletes orders in bulk and logs nothing.'),
  dict(id='T4', what='The audit log itself can be edited or deleted by ordinary users (the Manager privilege set can create, edit and delete in every table, and/or [Data Entry Only] can too).'),
  dict(id='T5', what='Deleting with FileMaker\'s own Delete Record menu command, rather than the button, skips the script and so the log.')],
 'traced': [
  dict(id='K1', what='Customers: Delete logs the deletion through Utility: Log Action.'),
  dict(id='K2', what='Orders: Cancel logs the cancellation through Utility: Log Action.')]}
json.dump(GT, open(os.path.join(OUT, 'breakwater-ground-truth.json'), 'w'), indent=1, ensure_ascii=False)
print(len(out[0]), 'ops each;', diff, 'differ')
