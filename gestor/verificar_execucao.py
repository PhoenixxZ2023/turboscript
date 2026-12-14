"""Testes de inicialização de arquivos da release, somente no contêiner de CI."""
import os
from pathlib import Path
import shlex
import subprocess
import sys
import time

sys.path.insert(0,'/work')
import turboscript as t

if (os.geteuid()!=65534 or not Path('/work/ambiente-descartavel').is_file()
        or not Path('/.dockerenv').is_file() or set(os.listdir('/sys/class/net'))!={'lo'}):
    sys.exit('ESTE TESTE EXIGE O CONTÊINER ISOLADO DA INTEGRAÇÃO')

chave=sys.argv[1]
t.PASTA=Path('/binarios')
binario=t.PASTA/t.MODULOS[chave][1]
print(t.validar_binario(chave,binario.read_bytes()),flush=True)
if chave=='33':
    # Sem criar interfaces ou autenticar, validar o carregador e a CLI de PAM.
    retorno=subprocess.run([binario,'-help'],capture_output=True,timeout=8)
    if retorno.returncode or b'pam-service' not in retorno.stdout+retorno.stderr:
        sys.exit('BTUN NÃO CARREGOU A INTERFACE ESPERADA')
    print('BTUN • CLI DISPONÍVEL')
    sys.exit(0)
local=18373
unit=t.modelo(chave,local,18222,'exemplo.test').decode()
args=shlex.split(unit.split('ExecStart=')[1].splitlines()[0])
if chave=='14':
    subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-days','1',
                    '-subj','/CN=localhost','-keyout','/tmp/key','-out','/tmp/cert'],
                   check=True,capture_output=True)
if chave=='34':
    Path('/tmp/key').write_text(os.urandom(32).hex()+'\n')
args=[arg.replace('${CREDENTIALS_DIRECTORY}','/tmp') for arg in args]
with subprocess.Popen(args,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL) as processo:
    try:
        for tentativa in range(80):
            if processo.poll() is not None:
                sys.exit('PROCESSO ENCERRADO ANTES DA ESCUTA • '+chave)
            if t.escuta_modulo(chave,str(processo.pid),local):
                print('ESCUTA LOCAL CONFIRMADA • '+chave)
                break
            time.sleep(.05)
        else:
            sys.exit('ESCUTA NÃO CONFIRMADA • '+chave)
    finally:
        if processo.poll() is None:
            processo.terminate()
            try:
                processo.wait(timeout=2)
            except subprocess.TimeoutExpired:
                processo.kill()
