"""Reproduz o executável portátil a partir da apresentação e do manifesto revisados."""
from pathlib import Path
import hashlib

raiz = Path(__file__).resolve().parents[1]
previa = (raiz/'TurboScript-teste.py').read_text()
def parte(inicio, fim):
    a = previa.index(inicio)
    return previa[a:previa.index(fim,a)]

cab = '''#!/usr/bin/python3 -IB
# TurboScript | gestor local v1
"""Gerenciador local de VPS para Linux. Não executa os módulos legados."""
from datetime import date, timedelta, datetime, timezone
import grp
import pwd
import stat
import subprocess
import tempfile
'''
dados = parte('import hashlib', 'def resposta(')
dados = dados.replace("'OPTIMIZAR': 'OTIMIZAR'", "'OPTIMIZAR VPS': 'MEMÓRIA DA VPS'").replace("'AUTOINICIAR SCRIPT': 'INÍCIO AUTOMÁTICO'", "'AUTOINICIAR SCRIPT': 'INÍCIO DOS SERVIÇOS'").replace("'HERRAMIENTAS': 'FERRAMENTAS'", "'HERRAMIENTAS BETA': 'DIAGNÓSTICOS', 'HERRAMIENTAS': 'FERRAMENTAS', 'DESINSTALAR SCRIPT': 'REMOVER TURBOSCRIPT', 'INSTALADOR DE PROTOCOLOS': 'SERVIÇOS E PROTOCOLOS'")
dados = dados.replace("    if not cor:", """    texto = texto.replace('(SSH/SSL/DROPBEAR/VMESS)', '(LINUX / SSH)')
    texto = texto.replace('(#EXPERIMENTAL)', '').replace('BADVPN', 'RAM').replace('TCP', 'CPU')
    texto = texto.replace('RAM [?]', 'RAM ' + v['mem_used_percent']).replace('CPU [?]', 'CPU ' + v['cpu_used'])
    texto = texto.replace(' [?]', '')
    if not cor:""")
interface = parte('COR = sys.stdout', 'def pergunta_dias(')
interface = '\n'.join(l for l in interface.splitlines() if 'BLOQUEADA =' not in l)
locais = {k:(raiz/'gestor'/f).read_bytes() for k,f in [('7','ponte.py'),('17','websocket.py')]}
cab += 'LOCAIS = ' + repr(locais) + '\n'
resultado = cab + dados + interface + '\n\n' + parte('def verificar(', 'def opcao(') + (raiz/'gestor/protocolos.py').read_text() + '\n\n' + (raiz/'gestor/logica.py').read_text()
compile(resultado, 'turboscript.py','exec')
print(hashlib.sha256(resultado.encode()).hexdigest())
(raiz/'turboscript.py').write_text(resultado)
