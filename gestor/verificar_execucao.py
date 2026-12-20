"""Testes de inicialização de arquivos da release, somente no contêiner de CI."""
import os
from pathlib import Path
import shlex
import socket
import ssl
import struct
import subprocess
import sys
import time

sys.path.insert(0,'/work')
import turboscript as t

if (os.geteuid()!=65534 or not Path('/work/ambiente-descartavel').is_file()
        or not Path('/.dockerenv').is_file() or set(os.listdir('/sys/class/net'))!={'lo'}):
    sys.exit('ESTE TESTE EXIGE O CONTÊINER ISOLADO DA INTEGRAÇÃO')

def verificar_xhttp(porta):
    # RFC 9113 §§ 3.2–3.4: ALPN h2, prefácio e SETTINGS inicial.
    contexto=ssl.create_default_context(cafile='/tmp/cert')
    contexto.set_alpn_protocols(['h2'])
    with socket.create_connection(('127.0.0.1',porta),timeout=4) as tcp:
        with contexto.wrap_socket(tcp,server_hostname='localhost') as tls:
            if tls.selected_alpn_protocol()!='h2':
                sys.exit('SSH_XHTTP NÃO NEGOCIOU HTTP/2')
            tls.sendall(b'PRI * HTTP/2.0\r\n\r\nSM\r\n\r\n'+b'\x00\x00\x00\x04\x00\x00\x00\x00\x00')
            with tls.makefile('rb') as entrada:
                quadro=entrada.read(9)
                tamanho=int.from_bytes(quadro[:3],'big')
                if (len(quadro)!=9 or quadro[3:5]!=b'\x04\x00'
                        or quadro[5:]!=b'\x00'*4 or tamanho>16384 or tamanho%6
                        or len(entrada.read(tamanho))!=tamanho):
                    sys.exit('SSH_XHTTP NÃO ENVIOU SETTINGS INICIAL VÁLIDO')
    print('SSH_XHTTP • CERTIFICADO VALIDADO, ALPN H2 E SETTINGS CONFIRMADOS',flush=True)


def verificar_udpgw(porta):
    # src/udpgw.rs, e2e_echo_roundtrip_v4, em PhoenixxZ2023/badvpn-promax.
    host='127.0.0.1'
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as udp:
        udp.bind((host,0))
        udp.settimeout(4)
        destino=socket.inet_aton(host)+struct.pack('!H',udp.getsockname()[1])
        with socket.create_connection((host,porta),timeout=4) as tcp, tcp.makefile('rb') as entrada:
            for conid,dados in ((257,bytes(range(32))),(258,bytes(range(240))*5)):
                cabecalho=struct.pack('<BH',0,conid)+destino
                quadro=cabecalho+dados
                tcp.sendall(struct.pack('<H',len(quadro))+quadro)
                recebido,origem=udp.recvfrom(2048)
                if recebido!=dados or origem[0]!=host:
                    sys.exit('UDPGW NÃO ENCAMINHOU O DATAGRAMA LOCAL INTACTO')
                resposta=dados[::-1]
                udp.sendto(resposta,origem)
                tamanho=int.from_bytes(entrada.read(2),'little')
                if tamanho!=len(quadro):
                    sys.exit('UDPGW DEVOLVEU UM TAMANHO DE QUADRO INCORRETO')
                retorno=entrada.read(tamanho)
                if retorno[1:]!=cabecalho[1:]+resposta:
                    sys.exit('UDPGW NÃO PRESERVOU DESTINO, CONEXÃO OU DADOS DA RESPOSTA')
    print('UDPGW • DATAGRAMAS IPv4 DE 32 E 1200 BYTES EM IDA E VOLTA',flush=True)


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
                    '-subj','/CN=localhost','-addext','subjectAltName=DNS:localhost','-keyout','/tmp/key','-out','/tmp/cert'],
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
        if chave=='14':
            verificar_xhttp(local)
        elif chave=='32':
            verificar_udpgw(local)
    finally:
        if processo.poll() is None:
            processo.terminate()
            try:
                processo.wait(timeout=2)
            except subprocess.TimeoutExpired:
                processo.kill()
