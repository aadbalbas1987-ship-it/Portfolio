"""Local, synthetic ingestion lab. No external access or executable e-mail content."""
import argparse, base64, binascii, csv, hashlib, io, json, os, re, sqlite3, sys, uuid
from contextlib import contextmanager
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from email.utils import parseaddr
from pathlib import Path

ROOT = Path(__file__).resolve().parent
AF = timezone(timedelta(hours=-3))
SENDER, MAILBOX = 'ventas@nexo.test', 'laboratorio@nexo.test'
COLS = ('periodo','fecha','factura','sucursal','moneda','bruto','descuento','neto','total_lote')
MAX_BYTES, MAX_ROWS = 256 * 1024, 5000
BRANCHES = {'Centro', 'Norte', 'Sur'}
LABELS = ('Llegada al corte','Origen esperado','Adjunto íntegro','Esquema','Tipos y fechas',
 'Moneda y unidad','Reenvío exacto','Facturas repetidas','Clave de sucursal','Conteo por lote',
 'Cuadre monetario','Volumen anómalo','Aislamiento','Paquete completo','SQL contra lote')
DEC = re.compile(r'\d{1,8}(?:\.\d{1,2})?\Z')

class Stop(Exception):
    pass

class Lab:
    def __init__(self, path=None, dsn=None):
        self.dsn = dsn if dsn is not None else os.getenv('NEXO_DB_URL')
        self.path = path or os.getenv('NEXO_SQLITE', 'estado/lab.sqlite')
        if not self.dsn:
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
    def _sql(self, c, sql, params=()):
        return c.execute(sql.replace('?', '%s') if self.dsn else sql, params)
    @contextmanager
    def session(self, write=False):
        if self.dsn:
            import psycopg
            c = psycopg.connect(self.dsn)
        else:
            c = sqlite3.connect(self.path,timeout=15)
            c.execute('PRAGMA foreign_keys=ON')
        try:
            if write:
                if self.dsn:
                    self._sql(c,'LOCK TABLE runs IN SHARE ROW EXCLUSIVE MODE')
                else:
                    c.execute('BEGIN IMMEDIATE')
            yield c
            c.commit()
        except BaseException:
            c.rollback()
            raise
        finally:
            c.close()
    def setup(self):
        schema=(ROOT/'schema.sql').read_text(encoding='utf-8')
        with self.session() as c:
            for statement in schema.split(';'):
                if statement.strip():
                    self._sql(c,statement.replace('CREATE VIEW IF NOT EXISTS','CREATE OR REPLACE VIEW') if self.dsn else statement)
    def put_run(self,c,u,period,status,filename,stamp,n,total,msg,sha,checks):
        self._sql(c,'INSERT INTO runs VALUES (?,?,?,?,?,?,?,?,?,?)',
                  (u,period,status,filename,stamp,n,None if total is None else str(total),msg,sha,json.dumps(checks,ensure_ascii=False)))
    def ingest(self, data, now=None):
        now=(now or datetime.now(AF)).astimezone(AF)
        stamp=now.isoformat()
        period=None
        u=uuid.uuid4().hex[:16]
        n=0
        total=sha=None
        checked={}
        # Do not store user-supplied paths, headers, or raw payload: only a digest and a safe filename.
        raw_name=data.get('filename','')
        name=raw_name if isinstance(raw_name,str) and re.fullmatch(r'[A-Za-z0-9_.-]{1,80}',raw_name) else '(sin archivo válido)'
        def mark(k, condition, msg, level='ERROR'):
            checked[k]={'id':f'V{k:02d}','control':LABELS[k-1],'state':'OK' if condition else level,'detail':msg}
            if not condition and level=='ERROR':
                raise Stop(msg)
        def results():
            return [checked.get(i,{'id':f'V{i:02d}','control':t,'state':'OMITIDO','detail':'No se alcanzó esta etapa'})
                    for i,t in enumerate(LABELS,1)]
        with self.session(write=True) as c:
            # Roll back any staged sales and pointer changes on rejection.
            self._sql(c,'SAVEPOINT candidate')
            status='rejected'
            msg=''
            try:
                sender=data.get('sender')
                match=isinstance(sender,str) and parseaddr(sender)[1].lower()==SENDER
                mark(2, match and data.get('mailbox')==MAILBOX and data.get('folder')=='INBOX',
                     'Casilla, carpeta y remitente del laboratorio')
                mark(3,name.endswith('.csv'),'Se requiere un adjunto CSV con nombre seguro')
                content=data.get('content_b64')
                if not isinstance(content,str) or len(content)>((MAX_BYTES+2)//3)*4:
                    mark(3,False,'Adjunto ausente o demasiado grande')
                try:
                    blob=base64.b64decode(content,validate=True)
                    text=blob.decode('utf-8-sig')
                except (binascii.Error,UnicodeError,ValueError):
                    mark(3,False,'Adjunto dañado: se espera Base64 válido y CSV UTF-8')
                mark(3,bool(text.strip()) and len(blob)<=MAX_BYTES and '\x00' not in text,
                     'Adjunto legible, no vacío y dentro del límite')
                sha=hashlib.sha256(blob).hexdigest()
                mark(7,not self._sql(c,"SELECT 1 FROM runs WHERE sha=? AND status='published'",(sha,)).fetchone(),
                     'Huella SHA-256 del adjunto', 'REPETIDO')
                if checked[7]['state']=='REPETIDO':
                    period=self._sql(c,"SELECT periodo FROM runs WHERE sha=? AND status='published'",(sha,)).fetchone()[0]
                    status,msg='duplicate','Reenvío exacto: no se republicó'
                else:
                    reader=csv.DictReader(io.StringIO(text,newline=''),strict=True)
                    field=reader.fieldnames or []
                    mark(4,len(field)==len(COLS) and set(field)==set(COLS),'Columnas obligatorias únicas: '+', '.join(COLS))
                    raw=list(reader)
                    n=len(raw)
                    mark(10,0<n<=MAX_ROWS,f'{n} filas leídas; límite {MAX_ROWS}')
                    rows=[]
                    def amount(x):
                        if not isinstance(x,str) or not DEC.fullmatch(x):raise ValueError
                        return Decimal(x)
                    for idx,r in enumerate(raw,2):
                        try:
                            if None in r or any(r[k] is None or not r[k].strip() for k in COLS):raise ValueError
                            di=date.fromisoformat(r['fecha'])
                            dp=date.fromisoformat(r['periodo'])
                            if di.isoformat()!=r['fecha'] or dp.isoformat()!=r['periodo'] or di!=dp:raise ValueError
                            if not re.fullmatch(r'FV-\d{4,8}',r['factura']):raise ValueError
                            b,d,v,t=(amount(r[k]) for k in ('bruto','descuento','neto','total_lote'))
                        except (ValueError,TypeError,KeyError):
                            mark(5,False,f'Fila {idx}: fecha, factura o importe inválido')
                        rows.append((dp.isoformat(),di.isoformat(),r['factura'],r['sucursal'],r['moneda'],b,d,v,t))
                    period=rows[0][0]
                    mark(5,all(r[0]==period for r in rows),'Tipos válidos y un solo período diario')
                    mark(1,period==now.date().isoformat() and now.time()<=time(18),
                         'Entrega del período hasta las 18:00 ART; los atrasos quedan registrados','AVISO')
                    mark(6,all(r[4]=='ARS' for r in rows),'Moneda ARS; importes en pesos con hasta dos decimales')
                    mark(8,len({r[2] for r in rows})==n,'Una fila por factura dentro del lote')
                    mark(9,all(r[3] in BRANCHES for r in rows),'Sucursales del catálogo ficticio')
                    mark(10,n==len(rows),f'{n} recibidas = {len(rows)} aceptadas + 0 rechazadas')
                    total=sum((r[7] for r in rows),Decimal(0))
                    mark(11,all(b-d==v and v>=0 and t==total for _,_,_,_,_,b,d,v,t in rows),
                         'Bruto − descuento = neto por factura y suma = total declarado del lote')
                    prev=self._sql(c,"SELECT r.rows_count FROM active a JOIN runs r ON r.id=a.run_id WHERE a.periodo<? ORDER BY a.periodo DESC LIMIT 1",(period,)).fetchone()
                    if prev:
                        mark(12, int(prev[0])*.5<=n<=int(prev[0])*2,'Comparación de filas con el último día anterior completo','REVISAR')
                    else:
                        checked[12]={'id':'V12','control':LABELS[11],'state':'NO_APLICA','detail':'Sin día comparable anterior'}
                    mark(13,True,'Transacción y bloqueo de escritura; una publicación a la vez')
                    mark(14,len(sha)==64 and len(rows)==n and all(len(r)==9 for r in rows),'Huella y paquete normalizado completos')
                    self.put_run(c,u,period,'published',name,stamp,n,total,'Pendiente de verificación SQL',sha,[])
                    if self.dsn:
                        self._pg_sales(c,u,rows)
                    else:
                        c.executemany('INSERT INTO sales VALUES (?,?,?,?,?,?,?,?,?)',
                         [(u, *r[:5], *(str(a) for a in r[5:8])) for r in rows])
                    row=self._sql(c,'SELECT COUNT(*),COALESCE(SUM(neto),0) FROM sales WHERE run_id=?',(u,)).fetchone()
                    mark(15,int(row[0])==n and Decimal(str(row[1])).quantize(Decimal('.01'))==total,
                         'Conteo e importes coinciden entre lote y filas almacenadas')
                    self._sql(c,'INSERT INTO active VALUES (?,?) ON CONFLICT(periodo) DO UPDATE SET run_id=excluded.run_id',(period,u))
                    status,msg='published','Lote validado; actualizado el tablero'
                    self._sql(c,'UPDATE runs SET message=?,checks=? WHERE id=?',(msg,json.dumps(results(),ensure_ascii=False),u))
            except (Stop,csv.Error) as e:
                self._sql(c,'ROLLBACK TO SAVEPOINT candidate')
                msg=str(e)
                if isinstance(e,csv.Error):
                    checked[3]={'id':'V03','control':LABELS[2],'state':'ERROR','detail':'Estructura CSV dañada'}
                    msg='Estructura CSV dañada'
            if status!='published':
                self.put_run(c,u,period,status,name,stamp,n,total,msg,sha,results())
            return {'id':u,'periodo':period,'status':status,'message':msg,'checks':results()}
    def _pg_sales(self,c,u,rows):
        with c.cursor() as cursor:
            cursor.executemany('INSERT INTO sales VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)',[(u,*r[:8]) for r in rows])
    def watch(self, now=None):
        now=(now or datetime.now(AF)).astimezone(AF)
        key=now.date().isoformat()
        with self.session(write=True) as c:
            if self._sql(c,"SELECT 1 FROM runs WHERE periodo=? AND status='published'",(key,)).fetchone():
                return {'status':'received','periodo':key}
            if now.time()<time(18):
                return {'status':'pending','periodo':key}
            if not self._sql(c,"SELECT 1 FROM runs WHERE periodo=? AND status='missing'",(key,)).fetchone():
                result=[{'id':'V01','control':LABELS[0],'state':'AVISO','detail':'No se publicó un lote válido al corte'}]
                self.put_run(c,uuid.uuid4().hex[:16],key,'missing','',now.isoformat(),0,None,result[0]['detail'],None,result)
            return {'status':'missing','periodo':key}
    def snapshot(self):
        with self.session() as c:
            # A single statement ensures run+total+visible table come from one database snapshot.
            by_period=self._sql(c,'SELECT r.periodo,r.id,r.received_at,s.factura,s.sucursal,s.neto FROM active a JOIN runs r ON r.id=a.run_id JOIN sales s ON s.run_id=r.id ORDER BY r.periodo DESC,s.factura').fetchall()
            current=by_period[0] if by_period else None
            visible=[{'factura':r[3],'sucursal':r[4],'neto':str(Decimal(str(r[5])).quantize(Decimal('.01')))} for r in by_period if current and r[1]==current[1]]
            total=sum((Decimal(r['neto']) for r in visible),Decimal(0))
            history=self._sql(c,'SELECT id,periodo,status,filename,received_at,message,checks FROM runs ORDER BY received_at DESC,id DESC LIMIT 40').fetchall()
            return {'vigente':None if not current else {'periodo':current[0],'id':current[1],'publicado':current[2],'total':str(total),'ventas':visible},
                    'historial':[dict(zip(('id','periodo','status','filename','received_at','message','checks'),(*x[:6],json.loads(x[6])))) for x in history]}
def envelope(path,name=None):
    return {'filename':name or path.name,'content_b64':base64.b64encode(path.read_bytes()).decode(),
            'sender':SENDER,'mailbox':MAILBOX,'folder':'INBOX'}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--db')
    p.add_argument('action',choices=['ingest','status','watch'])
    p.add_argument('csv',type=Path,nargs='?')
    p.add_argument('--at',help='Hora simulada ISO con zona, solo para el laboratorio')
    a=p.parse_args()
    now=datetime.fromisoformat(a.at) if a.at else None
    if now and now.tzinfo is None:p.error('Indicá la zona horaria')
    lab=Lab(path=a.db);lab.setup()
    if a.action=='ingest' and a.csv is None:p.error('Falta indicar el CSV')
    out=lab.ingest(envelope(a.csv),now) if a.action=='ingest' else lab.watch(now) if a.action=='watch' else lab.snapshot()
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
