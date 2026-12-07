"""Generate replay and proof, always in a temporary, disposable SQLite database."""
import base64, json, unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from lab import Lab, envelope
ROOT=Path(__file__).resolve().parents[1]
FIX=ROOT/'fixtures'
def date(k='09:00',day='2026-12-07'):return datetime.fromisoformat(f'{day}T{k}:00-03:00')
def file(n):return next(FIX.glob(f'{n:02d}-*.csv'))
class Checks(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory()
        self.lab=Lab(path=str(Path(self.tmp.name)/'test.sqlite'),dsn='')
        self.lab.setup()
    def tearDown(self):self.tmp.cleanup()
    def ingest(self,n=1,**changes):
        a=envelope(file(n));a.update(changes);return self.lab.ingest(a,date())
    def altered(self,old,new):
        data=file(1).read_text().replace(old,new,1).encode()
        return self.ingest(content_b64=base64.b64encode(data).decode())
    def test_initial_publish(self):
        r=self.ingest()
        self.assertEqual((r['status'],len(r['checks']),self.lab.snapshot()['vigente']['total']),('published',15,'100000.00'))
    def test_invalid_does_not_replace(self):
        self.ingest()
        prev=self.lab.snapshot()['vigente']
        r=self.ingest(2)
        self.assertEqual(r['status'],'rejected')
        self.assertEqual(r['checks'][10]['state'],'ERROR')
        self.assertEqual(prev,self.lab.snapshot()['vigente'])
    def test_corrected_and_previous_resend(self):
        self.ingest();self.ingest(2);self.ingest(3)
        self.assertEqual(self.ingest(1)['status'],'duplicate')
        self.assertEqual(self.lab.snapshot()['vigente']['total'],'125000.00')
        self.assertEqual(self.ingest(3)['status'],'duplicate')
    def test_wrong_origin(self):
        self.assertEqual(self.ingest(sender='otro@nexo.test')['checks'][1]['state'],'ERROR')
    def test_wrong_folder(self):
        self.assertEqual(self.ingest(folder='Archivo')['status'],'rejected')
    def test_wrong_encoding(self):
        self.assertEqual(self.ingest(content_b64='/w==')['checks'][2]['state'],'ERROR')
    def test_empty_attachment(self):
        self.assertEqual(self.ingest(content_b64='')['checks'][2]['state'],'ERROR')
    def test_duplicate_header(self):
        self.assertEqual(self.altered('bruto,descuento','bruto,bruto')['checks'][3]['state'],'ERROR')
    def test_wrong_currency(self):
        self.assertEqual(self.altered('Centro,ARS','Centro,USD')['checks'][5]['state'],'ERROR')
    def test_wrong_types(self):
        self.assertEqual(self.altered(',60000,',',precio,')['checks'][4]['state'],'ERROR')
    def test_duplicate_invoice(self):
        self.assertEqual(self.altered('FV-0002','FV-0001')['checks'][7]['state'],'ERROR')
    def test_unknown_dimension(self):
        self.assertEqual(self.altered('Centro,ARS','Zona inventada,ARS')['checks'][8]['state'],'ERROR')
    def test_watch_without_message_and_no_duplicates(self):
        self.assertEqual(self.lab.watch(date())['status'],'pending')
        for _ in range(2):self.assertEqual(self.lab.watch(date('18:05'))['status'],'missing')
        self.assertEqual(len(self.lab.snapshot()['historial']),1)
        self.ingest()
        self.assertEqual(self.lab.watch(date('18:06'))['status'],'received')
    def test_volume_threshold(self):
        self.ingest()
        lines=['periodo,fecha,factura,sucursal,moneda,bruto,descuento,neto,total_lote']
        lines += [f'2026-12-08,2026-12-08,FV-99{x:02},Centro,ARS,100,0,100,500' for x in range(5)]
        a=envelope(file(1));a['content_b64']=base64.b64encode(('\n'.join(lines)+'\n').encode()).decode()
        r=self.lab.ingest(a,date(day='2026-12-08'))
        self.assertEqual((r['status'],r['checks'][11]['state']),('published','REVISAR'))
    def test_rollback_if_database_check_fails(self):
        self.ingest()
        initial=self.lab.snapshot()['vigente']
        with self.lab.session(write=True) as c:
            c.execute('CREATE TRIGGER force_test_drift AFTER INSERT ON sales BEGIN UPDATE sales SET neto=neto+1 WHERE run_id=NEW.run_id AND factura=NEW.factura; END')
        r=self.ingest(3)
        self.assertEqual((r['status'],r['checks'][14]['state']),('rejected','ERROR'))
        self.assertEqual(initial,self.lab.snapshot()['vigente'])
    def test_simultaneous_mail_dedup(self):
        with ThreadPoolExecutor(max_workers=4) as ex:
            statuses=list(ex.map(lambda _:self.ingest()['status'],range(4)))
        self.assertEqual(sorted(statuses),['duplicate','duplicate','duplicate','published'])

def replay():
    labels=[
     ('1 · Lote válido','Primera publicación: ARS 100.000.'),
     ('2 · Archivo rechazado','Falló el cuadre. Sigue visible ARS 100.000.'),
     ('3 · Lote corregido','Nueva publicación: ARS 125.000.'),
     ('4 · Reenvío exacto','No se publicó dos veces. Sigue vigente ARS 125.000.')]
    replay=[]
    with TemporaryDirectory() as tmp:
        l=Lab(path=str(Path(tmp)/'replay.sqlite'),dsn='');l.setup()
        for i,(n,(label,desc)) in enumerate(zip([1,2,3,3],labels)):
            r=l.ingest(envelope(file(n)),date(f'09:0{i}'))
            # Evidence contains only synthetic inputs and an ephemeral local run ID.
            replay.append({'label':label,'description':desc,'result':r['status'],'state':l.snapshot()})
        assert [s['state']['vigente']['total'] for s in replay]==['100000.00','100000.00','125000.00','125000.00']
        assert [s['result'] for s in replay]==['published','rejected','published','duplicate']
    data=json.dumps(replay,ensure_ascii=False).replace('<','\\u003c')
    tmpl=(ROOT/'src'/'panel.html').read_text(encoding='utf-8')
    (ROOT/'Demo - Del correo al tablero.html').write_text(tmpl.replace('type="application/json">null</script>',f'type="application/json">{data}</script>',1),encoding='utf-8')
    (ROOT/'evidence'/'ejecucion-sintetica.json').write_text(json.dumps(replay,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':
    out=StringIO()
    result=unittest.TextTestRunner(stream=out,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Checks))
    txt=out.getvalue()
    print(txt,end='')
    if not result.wasSuccessful():raise SystemExit(1)
    (ROOT/'evidence'/'pruebas.txt').write_text(txt,encoding='utf-8')
    replay()
