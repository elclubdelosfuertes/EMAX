"""Saca app.html y base.html (lo que espera build.py) de la web que hay en el repo: es la versión más nueva.
Uso: python3 herramientas/fuente.py CARPETA"""
import os,re,sys
AQ=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(AQ);OUT=sys.argv[1]
b=open(os.path.join(AQ,'build.py'),encoding='utf-8').read()
ns={'__file__':os.path.join(AQ,'build.py')};exec(b[:b.index('def build(')],ns)
os.makedirs(OUT,exist_ok=True)
for a,name,short,shim in (('app','EMAX App · Dosis Máxima','EMAX',0),('base','EMAX Base','EMAX Base',1)):
    t=open(os.path.join(R,a,'index.html'),encoding='utf-8').read()
    ns['BUILD']=re.search(r'emax-build" content="(\d+)"',t).group(1)
    h='\n'+(ns['SHIM'] if shim else '')+ns['head'](name,short);c=ns['INST']+ns['CAB']
    if t.count(h)!=1 or t.count(c)!=1:sys.exit(f'{a}/index.html no cuadra con los archivos de herramientas/ (cabeza {t.count(h)}, pie {t.count(c)}). No se ha sacado nada.')
    open(os.path.join(OUT,a+'.html'),'w',encoding='utf-8').write(t.replace(h,'',1).replace(c,'',1));print(a+'.html listo')
