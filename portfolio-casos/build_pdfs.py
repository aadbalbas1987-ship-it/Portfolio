from pathlib import Path
import json
from io import BytesIO
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from xml.sax.saxutils import escape
from render import THEMES, BASE
W,H=960,600
for n,f in [('Normal','DejaVuSans.ttf'),('Bold','DejaVuSans-Bold.ttf')]:
    pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/dejavu/'+f))
CASES={
'01':('La venta bruta no te dice cuánto quedó',
      'Un comercio electrónico necesita entender qué mercados sostienen su venta neta. Si miramos solo pedidos o venta bruta, una devolución queda fuera de la decisión.',
      'Conservé el signo de las cancelaciones, separé ajustes y comparé solo meses completos. Revisé el mismo período y moneda en las consultas.',
      'No elegiría un mercado por el ranking de un mes. Miraría la recurrencia del liderazgo y el costo de distribución, que no aparece en la fuente.'),
'02':('Un atraso promedio no te dice a quién llamar',
      'Compras necesita decidir qué entregas escalar. Promediar líneas sin distinguir recibidas y abiertas puede esconder pedidos que ya vencieron.',
      'Separé puntualidad entre líneas recibidas de pendientes vencidas al corte. Abrí el resultado por proveedor y familia antes de atribuirle el problema a toda la cartera.',
      'Priorizaría el seguimiento de embalajes con el proveedor B y trataría las dos líneas abiertas como una lista distinta.'),
'03':('El saldo más grande no siempre es el primero que se cobra',
      'Tesorería necesita ordenar llamadas de cobro. Un saldo abierto mezcla facturas que todavía no vencen con atrasos que requieren otra prioridad.',
      'Fijé una fecha de corte, resté cobros aplicados hasta ese día y distribuí el saldo por antigüedad. Comprobé que los tramos sumaran el total abierto.',
      'Empezaría por las facturas de más de 60 días y validaría si están disputadas antes de elegir el próximo contacto.'),
'04':('Se puede tener demasiado stock y quedarse sin lo que se vende',
      'Operaciones tiene dos problemas opuestos: faltantes que pueden frenar ventas e inventario disponible que no rota.',
      'Usé unidades libres tras reservas y demanda observada de 28 días. Un SKU sin demanda observada se mide como capital inmovilizado, no como cobertura infinita.',
      'Atendería los dos quiebres primero. Después revisaría compras de Hogar y si la falta de ventas refleja estacionalidad, precio o falta de exhibición.'),
'05':('Si no llegó el archivo, no hay una corrida que pueda fallar',
      'Un tablero operativo promete información a primera hora. Medir solo las corridas ejecutadas excluye los días en que no llegó ningún archivo.',
      'Clasifiqué cada fecha esperada según la recepción y la publicación registradas. Separé tarde, sin archivo y no publicado. Los duplicados se miden aparte.',
      'Agregaría una alarma independiente por ausencia y avisos distintos para atraso y rechazo. Mantendría la última publicación válida.'),
}
def paint(c,color):
    c.setFillColor(HexColor(color));c.rect(0,0,W,H,fill=1,stroke=0)
def p(c,text,x,top,w,size,color,b=False,lead=None):
    s=ParagraphStyle('_',fontName='Bold' if b else 'Normal',fontSize=size,leading=lead or size*1.25,textColor=HexColor(color))
    q=Paragraph(escape(text),s);_,h=q.wrap(w,H)
    assert top+h<(594 if top>567 else 568),(text,top,h)
    q.drawOn(c,x,H-top-h)
    return top+h
def line(c,x1,top,x2,color):
    c.setStrokeColor(HexColor(color));c.setLineWidth(1);c.line(x1,H-top,x2,H-top)
def stamp(c,label,n,ink,accent):
    p(c,label,48,27,740,11,accent,True);line(c,48,566,912,accent)
    p(c,'ANDRÉS DÍAZ  /  PORTAFOLIO DE DATOS',48,573,500,9,ink,True)
    p(c,n,855,573,58,9,ink,True)
def photo(c,fp,x,top,w,h):
    im=Image.open(fp).convert('RGB')
    f=BytesIO();im.thumbnail((1152,720),Image.Resampling.LANCZOS);im.save(f,'JPEG',quality=75,optimize=True);f.seek(0)
    c.drawImage(ImageReader(f),x,H-top-h,w,h,mask=None)
def case(folder):
    k=folder.name[:2];d=json.loads((folder/'dashboard.json').read_text())
    bg,panel,ink,mute,accent,stroke,light,mode=THEMES[k]
    title,problem,analysis,decision=CASES[k]
    c=canvas.Canvas(str(folder/'caso.pdf'),pagesize=(W,H),pageCompression=1)
    c.setTitle(d['title']+' | Andrés Díaz')
    paint(c,bg);stamp(c,d['eyebrow'],'01 / 02',ink,accent)
    p(c,title,48,67,820,34,ink,True,41)
    y=175
    for label,value in [('01 / La pregunta',problem),('02 / Qué comprobé',analysis),('03 / Qué haría',decision)]:
        p(c,label,49,y,242,14,accent,True);p(c,value,292,y-2,600,18,ink,False,24)
        line(c,48,y+76,912,stroke);y+=101
    p(c,d['source'],49,510,845,12,mute)
    c.showPage()
    paint(c,bg);stamp(c,'EVIDENCIA  /  '+d['eyebrow'],'02 / 02',ink,accent)
    photo(c,folder/'tablero.png',92,54,776,485)
    c.showPage();c.save()

def special():
    out=BASE/'06-presentacion'/'presentacion-andres-diaz.pdf'
    c=canvas.Canvas(str(out),pagesize=(W,H),pageCompression=1)
    c.setTitle('Antes de mostrar el número | Andrés Díaz')
    white='#f0f1ed';ink='#172136';muted='#364659';accent='#a13b30'
    paint(c,white);stamp(c,'PRESENTACIÓN PROFESIONAL','01 / 04',ink,accent)
    p(c,'Antes de mostrar el número',48,131,810,60,ink,True,67)
    p(c,'Andrés Díaz',49,315,750,33,accent,True)
    p(c,'Finanzas, datos y automatización',50,382,800,22,ink)
    p(c,'De una pregunta de negocio a un resultado que otra persona puede verificar.',50,436,785,20,muted)
    c.showPage()
    paint(c,ink);stamp(c,'02 / LA FORMA DE TRABAJAR','02 / 04',white,'#eaa593')
    p(c,'No empiezo por el gráfico',48,65,860,40,white,True)
    for i,(t,b) in enumerate([
        ('Qué decisión está en juego','Defino quién usa el resultado y qué tendría que cambiar si el número sube o baja.'),
        ('De dónde sale el importe','Identifico la fuente y el nivel de detalle; documento las reglas y lo que queda fuera.'),
        ('Qué prueba me haría cambiar de idea','Cruzo conteos y totales. Si no cierran, el informe se explica o se corrige antes de difundirlo.')
    ]):
        y=162+i*110;p(c,f'0{i+1}',49,y,67,25,'#eaa593',True)
        p(c,t,119,y-2,740,22,white,True);p(c,b,120,y+36,760,17,'#d0dce4')
    c.showPage()
    paint(c,white);stamp(c,'03 / UNA REGLA QUE SE PUEDE AUDITAR','03 / 04',ink,accent)
    p(c,'Repartir sin duplicar',48,65,860,42,ink,True)
    p(c,'Ejemplo ficticio inspirado en una necesidad real de control: repartir un costo compartido sin sumarlo dos veces.',49,148,830,21,ink)
    for x,w,t,v in [(48,266,'Costo de origen','100.000'),(347,266,'Unidad A · 60 %','60.000'),(647,265,'Unidad B · 40 %','40.000')]:
        c.setFillColor(HexColor('#e1e7ec'));c.roundRect(x,H-351,w,111,10,fill=1,stroke=0)
        p(c,t,x+16,255,w-26,16,muted,True);p(c,v,x+16,289,w-26,33,ink,True)
    p(c,'Prueba: 60.000 + 40.000 = 100.000 · saldo sin asignar: 0',48,397,866,23,accent,True)
    p(c,'El total se reconcilia con la fuente; cada destino conserva la regla aplicada. Ninguna cifra corresponde a una empresa real.',48,454,850,16,muted)
    c.showPage()
    paint(c,white);stamp(c,'04 / EXPERIENCIA Y PRÁCTICA','04 / 04',ink,accent)
    p(c,'Lo que hago, y lo que estoy construyendo',48,63,846,35,ink,True)
    p(c,'Experiencia',48,167,260,21,accent,True)
    p(c,'Más de una década en administración y finanzas. Análisis de costos y rentabilidad, control de gestión, reportes con Excel y Power Query y trabajo con reglas de tableros sobre ERP.',320,167,570,18,ink)
    line(c,48,268,912,'#bfc6c7')
    p(c,'Portfolio',48,292,260,21,accent,True)
    p(c,'SQL, Python y visualización para ventas, compras, cobranzas, inventario y calidad. Un caso usa una fuente pública; los otros son escenarios sintéticos. n8n se plantea en laboratorio, no como un despliegue laboral.',320,292,570,18,ink)
    line(c,48,405,912,'#bfc6c7')
    p(c,'Busco roles de análisis de datos y BI donde entender el negocio sea tan importante como construir el tablero.',48,448,842,25,ink,True)
    c.showPage();c.save()

if __name__=='__main__':
    for f in sorted(BASE.glob('0[1-5]-*')):case(f)
    special()
