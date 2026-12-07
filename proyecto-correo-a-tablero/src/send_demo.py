"""Send only bundled fixtures to the local GreenMail mailbox, never to real addresses."""
import argparse,smtplib
from email.message import EmailMessage
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('fixture',choices=['01','02','03'])
a=p.parse_args()
base=Path(__file__).resolve().parents[1]/'fixtures'
f=next(base.glob(a.fixture+'-*.csv'))
m=EmailMessage()
m['Subject']='Nexo | Lote ficticio '+a.fixture
m['From']='ventas@nexo.test'
m['To']='laboratorio@nexo.test'
m.set_content('Adjunto de demostración. Ningún dato empresarial real.')
m.add_attachment(f.read_bytes(),maintype='text',subtype='csv',filename=f.name)
with smtplib.SMTP('127.0.0.1',3025,timeout=10) as s:s.send_message(m)
print('Enviado al laboratorio local:',f.name)
