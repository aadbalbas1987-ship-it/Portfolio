"""Empaqueta una vista web que no consulta discos ni servidores al abrir."""
from generar import ROOT,generate
import json
t,m=generate()
d={'metrics':m,'tables':{k:[dict(zip((f for f,_ in fields),r)) for r in rows] for k,(fields,rows) in t.items()}}
tmpl=(ROOT/'src/demo.html').read_text(encoding='utf-8')
p=ROOT/'Nexo - Demo interactiva.html'
p.write_text(tmpl.replace('__DATA__',json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('<','\\u003C')),encoding='utf-8')
print(p, p.stat().st_size)
