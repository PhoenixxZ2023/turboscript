"""Teste de integração restrito à VM descartável e à rede local sem saída."""
import ipaddress
import os
from pathlib import Path
import pwd
import runpy
import secrets
import socket
import struct
import subprocess
import sys
import time

run = lambda *args, **kw: subprocess.run(args, check=True, **kw)
GH = Path('core/modulos.py').exists()
unit = 'turbogh-btun' if GH else 'turboscript-btun'
nic = 'tgbtun0' if GH else 'tsbtun0'
user = 'ts_e2e'
dst = socket.inet_aton('10.77.0.1')


def setup():
    if GH:
        ctx = {'__name__':'lab'}
        for file in ['core/artefatos.py','core/modulos.py']:
            exec(compile(Path(file).read_bytes(), file, 'exec'),ctx)
        ctx['prepare_tun']()
        ctx['btun_ready']()
        config = ctx['render']('btun',listen=7301)
    else:
        mod = runpy.run_path('turboscript.py')
        mod['preparar_tun']()
        mod['requisitos_btun']()
        config = mod['modelo']('33',7301).decode()
    # O systemd do host enxerga o sysfs externo ao namespace de teste.
    config = config.replace('ConditionPathExists=/sys/class/net/tgbtun0\n','')
    service = Path('/run/systemd/system') / (unit+'.service')
    with service.open('x') as f:
        f.write(config+'\n[Service]\nNetworkNamespacePath=/run/netns/btun-ci\n')
    run('useradd','-M','-U','-d','/nonexistent','-s','/bin/false' if GH else '/usr/sbin/nologin',
        '-c','TurboGH' if GH else 'TurboScript-v1 2099-01-01 ativa',user)
    if GH:
        record = Path('/etc/adm-lite/userDIR') / user
        record.parent.mkdir(parents=True,mode=0o700)
        record.write_text(f'uid: {pwd.getpwnam(user).pw_uid}\ndata: 2099-01-01\n')
    print('OK TUN',nic,flush=True)


def checksum(data):
    n = sum(v[0] for v in struct.iter_unpack('!H',data))
    while n >> 16:
        n = (n & 65535) + (n >> 16)
    return struct.pack('!H',65535-n)


def probe(mode, secret, valid):
    with socket.socket(socket.AF_INET, mode) as s:
        s.settimeout(12)
        s.connect(('127.0.0.1',7301))
        def read(n):
            data = s.recv(n, socket.MSG_WAITALL)
            assert len(data)==n, 'resposta incompleta'
            return data
        def exchange(kind, payload=b''):
            s.sendall(struct.pack('!BBI',kind,0,len(payload))+payload)
            if mode==socket.SOCK_DGRAM:
                packet = s.recv(65535)
                header = packet[:6]
            else:
                header = read(6)
            typ,flags,size = struct.unpack('!BBI',header)
            assert typ==(2 if kind==1 else kind) and not flags and 0<size<65536
            body = packet[6:] if mode==socket.SOCK_DGRAM else read(size)
            assert len(body)==size
            return body
        s.sendall(b'DTUNNEL/1.1 CLIENT_HELLO\r\n')
        assert read(26)==b'DTUNNEL/1.1 SERVER_HELLO\r\n'
        reply=exchange(1,(user+':'+secret).encode())
        assert reply[0]==int(valid), 'resultado PAM inesperado'
        if not valid:
            return
        src=exchange(3)
        assert len(src)==4 and src!=dst and ipaddress.ip_address(src) in ipaddress.ip_network('10.77.0.0/16')
        for seq,size in enumerate((32,1200,128)):
            ping=struct.pack('!BBHHH',8,0,0,3050,seq)+secrets.token_bytes(size)
            ping=ping[:2]+checksum(ping)+ping[4:]
            ip=struct.pack('!BBHHHBBH4s4s',69,0,20+len(ping),seq,0,64,1,0,src,dst)
            packet=exchange(4,ip[:10]+checksum(ip)+ip[12:]+ping)
            assert packet[12:20]==dst+src and packet[9]==1 and packet[20:22]==bytes(2)
            assert packet[24:]==ping[4:] and checksum(packet[20:])==bytes(2)
        print('OK',mode.name,socket.inet_ntoa(src),'3 respostas ICMP',flush=True)


def test():
    pw=secrets.token_hex(24)
    run('chpasswd',input=f'{user}:{pw}\n'.encode())
    time.sleep(1)
    probe(socket.SOCK_STREAM,pw+'x',False)
    print('OK senha incorreta recusada',flush=True)
    probe(socket.SOCK_STREAM,pw,True)
    probe(socket.SOCK_DGRAM,pw,True)
    run('chage','-E','2000-01-01',user)
    probe(socket.SOCK_STREAM,pw,False)
    print('OK conta vencida recusada',flush=True)
    run('chage','-E','2099-01-01',user)
    run('systemctl','restart',unit)
    time.sleep(1)
    probe(socket.SOCK_STREAM,pw,True)
    probe(socket.SOCK_DGRAM,pw,True)
    run('ip','-s','link','show',nic)
    print('OK reinicialização do serviço',flush=True)


if __name__=='__main__':
    if os.getuid()!=0 or not Path('/run/btun-ci-vm').is_file() or subprocess.check_output(['ip','netns','identify']).strip()!=b'btun-ci':
        sys.exit('EXCLUSIVO DA VM DESCARTÁVEL')
    if subprocess.check_output(['ip','route','show','default']).strip():
        sys.exit('REDE NÃO ISOLADA')
    (setup if sys.argv[1:]==['setup'] else test)()
