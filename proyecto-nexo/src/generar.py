"""Caso ficticio reproducible. No lee archivos, secretos ni fuentes externas."""
from datetime import date,timedelta
from pathlib import Path
from collections import Counter,defaultdict
import csv,json,sqlite3
ROOT=Path(__file__).resolve().parents[1]
CUT=date(2026,11,30)
S={}
def table(n,columns,rows):
    S[n]=(columns,[list(row) for row in rows])
def ts(cols):
    return [tuple(x.split(':')) if ':' in x else (x,'text') for x in cols.split()]
def put(n,c,r):table(n,ts(c),r)
def generate():
    S.clear()
    put('Sucursal','Sucursal Zona',[('Norte','Norte'),('Centro','Centro'),('Sur','Sur')])
    put('Producto','SKU Producto Categoria Costo:int Precio:int Minimo:int',[
        ('NX01','Router Nova','Redes',92000,158000,8),('NX02','Hub Atlas','Accesorios',44000,79000,8),
        ('NX03','Monitor Lumen','Pantallas',155000,234000,6),('NX04','Teclado Pulse','Accesorios',27000,49000,8),
        ('NX05','Dock Vertex','Accesorios',69000,113000,7),('NX06','Switch Orbit','Redes',126000,193000,6),
        ('NX07','Monitor Nimbo','Pantallas',177000,263000,5),('NX08','Cámara Flux','Accesorios',34000,59000,7)])
    put('Cliente','Cliente Segmento',[('Bruma Digital','Empresa'),('Prisma Retail','Distribuidor'),('Órbita Studio','Empresa'),('Alba Sistemas','Empresa'),('Mostrador','Contado')])
    put('Proveedor','Proveedor Familia',[('Vector Mayorista','Hardware'),('Meridiano Supply','Hardware'),('Nodo Logístico','Servicios')])
    ds=[date(2026,9,1)+timedelta(days=i) for i in range(214)]
    nom=['','Ene','Feb','Mar','Abr','May','Jun','Jul','Ago','Sep','Oct','Nov','Dic']
    put('Calendario','Fecha:date Periodo Mes',[ (d.isoformat(),d.strftime('%Y-%m'),nom[d.month]+' '+str(d.year)) for d in ds])
    prod=dict((r[0],r) for r in S['Producto'][1]); bs=[r[0] for r in S['Sucursal'][1]]
    sk=list(prod); cust=[r[0] for r in S['Cliente'][1]]
    ventas=[]; cobros=[]; oc=[]; pagos=[]; mov=[]
    invseq=0
    for b in bs:
        for s in sk:
            mov.append((f'INI-{b}-{s}','2026-09-01',b,s,'Apertura', (14 if (b,s)==('Norte','NX01') else 19 if (b,s)==('Norte','NX02') else 12),prod[s][3]))
    for i in range(72):
        n=i//24; j=i%24; b=bs[(j//8+n)%3]; s=sk[j%8]; d=date(2026,9+n,2+j)
        qty=1+(j*13+n*5)%4 + (2 if n==2 else 0)
        p=prod[s][4]; c=prod[s][3]
        cli=cust[(j+n)%5]; f=f'FV-{i+1:04d}'; invseq+=1
        disc=(p*qty*(3 if n==0 else 4 if n==1 else 8))//100
        gross=p*qty; net=gross-disc
        due=d+timedelta(days=0 if cli=='Mostrador' else 21)
        ventas.append((f,d.isoformat(),due.isoformat(),b,s,cli,qty,gross,disc,net,c*qty))
        mov.append((f,d.isoformat(),b,s,'Venta',-qty,c))
        if cli=='Mostrador' or n==0 or (n==1 and j%7!=0):
            t=d if cli=='Mostrador' else min(CUT,due+timedelta(days=j%5))
            cobros.append((f'CB-{len(cobros)+1:04d}',f,t.isoformat(),b,cli,net))
        elif j%4==0:
            cobros.append((f'CB-{len(cobros)+1:04d}',f,(d+timedelta(days=2)).isoformat(),b,cli,net//3))
    # Ventas fuertes a crédito: quedan las dos partidas que se pueden acelerar.
    for s,qty,cli in [('NX01',22,'Bruma Digital'),('NX02',18,'Prisma Retail')]:
        f=f'FV-{len(ventas)+1:04d}'; p=prod[s][4]; c=prod[s][3]; d=date(2026,11,26); gross=qty*p
        ventas.append((f,d.isoformat(),'2026-12-24','Norte',s,cli,qty,gross,gross//10,gross-gross//10,c*qty))
        mov.append((f,d.isoformat(),'Norte',s,'Venta',-qty,c))
    # Recepciones reales antes de los consumos; órdenes abiertas separadas de cuentas por pagar.
    for j,b in enumerate(bs):
        for k,s in enumerate(sk):
            c=prod[s][3]; qty=(16 if (b,s)==('Norte','NX01') else 14 if (b,s)==('Norte','NX02') else 3+(j+k)%5)
            f=f'OC-{len(oc)+1:04d}'; pr='Vector Mayorista' if k%2==0 else 'Meridiano Supply'
            d=date(2026,10,5+(k%4)); recv=d+timedelta(days=(k%4)+1); due=recv+timedelta(days=40 if (j+k)%3 else 58)
            oc.append((f,d.isoformat(),recv.isoformat(),due.isoformat(),b,s,pr,'Recibida',qty,c*qty,'No'))
            mov.append((f,recv.isoformat(),b,s,'Recepción',qty,c))
            if (j+k)%3==1:
                amt=qty*c
                pagos.append((f'PG-{len(pagos)+1:04d}',f,min(CUT,due).isoformat(),b,pr,amt if k%2 else amt//2))
    for b,s,qty,cost,due,flag in [
        ('Norte','NX01',20,1840000,'2026-12-08','No'),
        ('Centro','NX07',14,2478000,'2026-12-04','Sí'),
        ('Sur','NX03',8,1240000,'2026-12-09','No'),
        ('Centro','NX05',5,345000,'2027-01-05','No')]:
        f=f'OC-{len(oc)+1:04d}'; oc.append((f,'2026-11-28',None,due,b,s,'Vector Mayorista','Abierta',qty,cost,flag))
    put('Venta','Factura Fecha:date Vence:date Sucursal SKU Cliente Unidades:int Bruto:int Descuento:int Neto:int CostoVenta:int',ventas)
    put('Cobro','Cobro Factura Fecha:date Sucursal Cliente Importe:int',cobros)
    put('Compra','Orden Fecha:date Recepcion:date Vence:date Sucursal SKU Proveedor Estado Unidades:int Importe:int Diferible',oc)
    put('Pago','Pago Orden Fecha:date Sucursal Proveedor Importe:int',pagos)
    put('Movimiento','Referencia Fecha:date Sucursal SKU Tipo Cantidad:int CostoUnit:int',mov)
    sal=Counter(); sal_sales=Counter(); inbound=Counter()
    for _,d,b,s,k,q,c in mov:
        sal[b,s]+=q
        if k=='Venta' and d>='2026-11-01':sal_sales[b,s]-=q
    for f,d,r,v,b,s,p,e,q,c,g in oc:
        if e=='Abierta':inbound[b,s]+=q
    put('StockCorte','Sucursal SKU Stock:int Minimo:int Venta30:int PorRecibir:int Valor:int Estado',[
        (b,s,q,prod[s][5],sal_sales[b,s],inbound[b,s],q*prod[s][3],'Quiebre' if q==0 else 'Bajo mínimo' if q<prod[s][5] else 'Sobreinventario' if q>=2*prod[s][5] and sal_sales[b,s]<=2 else 'Sano')
        for (b,s),q in sorted(sal.items())])
    suma=Counter(); sumap=Counter()
    for r in cobros:suma[r[1]]+=r[-1]
    for r in pagos:sumap[r[1]]+=r[-1]
    cuentas=[]
    for f,d,v,b,s,p,q,g,dc,n,c in ventas:
        a=n-suma[f]
        cuentas.append((f,'Cobrar',d,v,b,p,n,suma[f],a,'Cerrado' if not a else 'Vencido' if v<=CUT.isoformat() else 'Por vencer',s))
    for f,d,r,v,b,s,p,e,q,c,g in oc:
        if e!='Recibida':continue
        a=c-sumap[f]
        cuentas.append((f,'Pagar',r,v,b,p,c,sumap[f],a,'Cerrado' if not a else 'Vencido' if v<=CUT.isoformat() else 'Por vencer',s))
    put('Cuenta','Documento Tipo Emision:date Vence:date Sucursal Contraparte Original:int Aplicado:int Saldo:int Estado SKU',cuentas)
    scen=['Base','Adelantar cobro','Diferir compra','Combinado']
    put('Escenario','Escenario',[(s,) for s in scen])
    weeks=[CUT+timedelta(days=1+7*i) for i in range(13)]
    put('Semana','Semana:date Etiqueta',[(d.isoformat(),d.strftime('%d/%m/%y')) for d in weeks])
    caja=[]
    def add(sc,d,b,ref,tipo,mont):
        d=max(date.fromisoformat(d) if isinstance(d,str) else d,weeks[0])
        caja.append((sc,d.isoformat(),weeks[(d-weeks[0]).days//7].isoformat(),b,ref,tipo,mont))
    # El saldo inicial se concilia con una apertura y movimientos reales hasta el corte.
    # Cada sucursal tiene su propia apertura; el tablero suma flujos pero no suma saldos semanales.
    expenses={'Norte':-5250426,'Centro':-6534812,'Sur':-5207772}
    ap=[]
    for b,ajustado in expenses.items():
        actual=sum(r[-1] for r in cobros if r[3]==b)-sum(r[-1] for r in pagos if r[3]==b)
        # Se modelan egresos operativos reales de la simulación por separado de pagos a proveedor.
        apertura=500000
        target=apertura+actual+ajustado
        ap.append((b,apertura,actual,ajustado,target))
    put('CajaCorte','Sucursal Apertura:int NetoAplicado:int OtrosMovimientos:int CajaInicial:int',ap)
    for sc in scen:
        for f,t,d,v,b,p,o,apl,m,status,s in cuentas:
            if m==0:continue
            if t=='Cobrar':
                vd=date.fromisoformat(v)
                # Facturas vencidas se pronostican con fecha operativa, nunca se asume cobro inmediato.
                date_p=vd+timedelta(days=14) if vd>CUT else date(2026,12,22)+timedelta(days=int(f[-2:])%7)
                if f=='FV-0073' and sc in ('Adelantar cobro','Combinado'):date_p=date(2026,12,3)
                add(sc,date_p,b,f,'Cobranza',m)
            else:
                add(sc,v,b,f,'Pago comprometido',-m)
        for f,d,r,v,b,s,p,e,q,c,flag in oc:
            if e!='Abierta':continue
            vd='2026-12-22' if flag=='Sí' and sc in ('Diferir compra','Combinado') else v
            add(sc,vd,b,f,'Compra planificada',-c)
        for i,d in enumerate(weeks):
            b=bs[i%3]
            add(sc,d+timedelta(days=2),b,f'OP-{i+1:02d}','Otros egresos',-140000 if i<8 else -110000)
    put('Flujo','Escenario Fecha:date Semana:date Sucursal Referencia Tipo Importe:int',caja)
    metas=[]
    for m in (9,10,11):
        for b in bs:metas.append((date(2026,m,1).isoformat(),b,3100000 if m==11 else 2100000))
    put('Meta','Fecha:date Sucursal MetaVenta:int',metas)
    metrics=validate()
    return S,metrics

def validate():
    def rr(n):return S[n][1]
    conn=sqlite3.connect(':memory:')
    for n,(fields,rows) in S.items():
        conn.execute('CREATE TABLE "'+n+'" ('+','.join('"'+f+'" '+('INTEGER' if t=='int' else 'TEXT') for f,t in fields)+')')
        conn.executemany('INSERT INTO "'+n+'" VALUES ('+','.join('?' for _ in fields)+')',rows)
    def scalar(q):return conn.execute(q).fetchone()[0]
    checks=[]
    def ck(t,q):
        v=scalar(q); checks.append({'control':t,'estado':'OK' if v==0 else 'ERROR','diferencias':v});assert v==0,(t,v)
    ck('Facturas sin duplicados','SELECT count(*)-count(DISTINCT Factura) FROM Venta')
    ck('Órdenes sin duplicados','SELECT count(*)-count(DISTINCT Orden) FROM Compra')
    ck('Venta neta = bruto menos descuentos','SELECT count(*) FROM Venta WHERE Neto<>Bruto-Descuento')
    ck('Cobros con factura conocida','SELECT count(*) FROM Cobro c LEFT JOIN Venta v USING(Factura) WHERE v.Factura IS NULL OR c.Cliente<>v.Cliente OR c.Sucursal<>v.Sucursal')
    ck('Pagos con orden recibida','SELECT count(*) FROM Pago p LEFT JOIN Compra c USING(Orden) WHERE c.Orden IS NULL OR c.Estado<>\'Recibida\' OR p.Sucursal<>c.Sucursal OR p.Proveedor<>c.Proveedor')
    ck('Cobros y pagos al corte',"""SELECT (SELECT count(*) FROM Cobro WHERE Fecha>'2026-11-30')+(SELECT count(*) FROM Pago WHERE Fecha>'2026-11-30')""")
    ck('Sin saldos negativos','SELECT count(*) FROM Cuenta WHERE Saldo<0 OR Saldo<>Original-Aplicado')
    ck('Saldo por cobrar conciliado por factura',"""SELECT count(*) FROM Cuenta c JOIN Venta v ON c.Documento=v.Factura WHERE c.Tipo='Cobrar' AND c.Saldo<>v.Neto-coalesce((SELECT sum(Importe) FROM Cobro p WHERE p.Factura=v.Factura),0)""")
    ck('Saldo por pagar conciliado por orden',"""SELECT count(*) FROM Cuenta c JOIN Compra v ON c.Documento=v.Orden WHERE c.Tipo='Pagar' AND c.Saldo<>v.Importe-coalesce((SELECT sum(Importe) FROM Pago p WHERE p.Orden=v.Orden),0)""")
    ck('Compras abiertas no duplican cuentas a pagar','SELECT count(*) FROM Compra c JOIN Cuenta u ON c.Orden=u.Documento WHERE c.Estado=\'Abierta\'')
    ck('Cada compra recibida genera entrada','SELECT count(*) FROM Compra c LEFT JOIN Movimiento m ON c.Orden=m.Referencia WHERE c.Estado=\'Recibida\' AND (m.Referencia IS NULL OR c.Unidades<>m.Cantidad OR m.Fecha<>c.Recepcion)')
    ck('Cada venta genera salida al costo','SELECT count(*) FROM Venta v LEFT JOIN Movimiento m ON v.Factura=m.Referencia WHERE m.Referencia IS NULL OR m.Cantidad<>-v.Unidades OR m.CostoUnit*v.Unidades<>v.CostoVenta')
    ck('Stock por SKU y sucursal conciliado','SELECT count(*) FROM StockCorte s WHERE Stock<0 OR Valor<>Stock*(SELECT Costo FROM Producto p WHERE s.SKU=p.SKU) OR Stock<>(SELECT sum(m.Cantidad) FROM Movimiento m WHERE s.Sucursal=m.Sucursal AND s.SKU=m.SKU)')
    ck('Caja inicial reconciliada','SELECT count(*) FROM CajaCorte WHERE CajaInicial<>Apertura+NetoAplicado+OtrosMovimientos')
    ck('Todos los eventos de cada escenario aparecen una vez','SELECT count(*) FROM (SELECT Referencia, Tipo, count(DISTINCT Escenario) n, count(*) f, count(DISTINCT Importe) m FROM Flujo GROUP BY 1,2 HAVING n<>4 OR f<>4 OR m<>1)')
    ck('Sólo cambia la fecha de dos movimientos entre escenarios',"""SELECT count(*) FROM (SELECT Referencia, count(DISTINCT Fecha) d FROM Flujo GROUP BY 1 HAVING d>1 AND Referencia NOT IN ('FV-0073','OC-0026'))""")
    ck('Fechas pronosticadas dentro de las 13 semanas','SELECT count(*) FROM Flujo f LEFT JOIN Semana s USING(Semana) WHERE s.Semana IS NULL OR f.Fecha<f.Semana OR julianday(f.Fecha)-julianday(f.Semana)>6')
    ck('No hay stock negativo en ningún cierre diario',"""SELECT count(*) FROM (SELECT sum(sum(Cantidad)) OVER (PARTITION BY Sucursal,SKU ORDER BY Fecha) q FROM Movimiento GROUP BY Sucursal,SKU,Fecha) WHERE q<0""")
    out={'checks':checks,'total':{n:len(v[1]) for n,v in S.items()},'periodos':{},'escenarios':{},'corte':CUT.isoformat()}
    for m in ('09','10','11'):
        net,cm,d=conn.execute('SELECT sum(Neto),sum(CostoVenta),sum(Descuento) FROM Venta WHERE substr(Fecha,6,2)=?',(m,)).fetchone()
        out['periodos'][m]={'ventas':net,'margen':net-cm,'descuento':d}
    for (s,) in rr('Escenario'):
        acc=scalar('SELECT sum(CajaInicial) FROM CajaCorte')
        arr=[]
        for (d,_) in rr('Semana'):
            cur=conn.execute('SELECT coalesce(sum(Importe),0) FROM Flujo WHERE Escenario=? AND Semana=?',(s,d)).fetchone()[0]
            acc+=cur
            arr.append([d,cur,acc])
        out['escenarios'][s]={'semanas':arr,'minimo':min(x[2] for x in arr),'negativas':sum(x[2]<0 for x in arr)}
    assert out['periodos']['11']['ventas']>out['periodos']['10']['ventas']
    assert out['escenarios']['Base']['minimo']<out['escenarios']['Combinado']['minimo'] and out['escenarios']['Base']['minimo']<0
    assert len({v['semanas'][-1][-1] for v in out['escenarios'].values()})==1
    return out

def export():
    tables,metrics=generate()
    (ROOT/'datos').mkdir(exist_ok=True)
    for n,(fields,rows) in tables.items():
        with (ROOT/'datos'/f'{n}.csv').open('w',encoding='utf-8',newline='') as f:
            w=csv.writer(f,lineterminator='\n');w.writerow([k for k,t in fields]);w.writerows(rows)
    (ROOT/'datos'/'conciliacion.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in metrics.items() if k not in ('escenarios','checks')},ensure_ascii=False))
    print(len(metrics['checks']),'conciliaciones;',[(s,v['minimo'],v['negativas']) for s,v in metrics['escenarios'].items()])
if __name__=='__main__':export()
