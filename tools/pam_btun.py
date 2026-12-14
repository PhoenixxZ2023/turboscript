"""Perfil opcional do BTUN. Execute com /usr/bin/python3 -I -B."""
import datetime
import grp
import os
from pathlib import Path
import pwd
import re
import socket
import stat
import struct
import subprocess
import sys
import tempfile

NAME = 'turboscript-btun'
USER = 'ts-btun'
APP = Path('/usr/lib') / (NAME + '-pam.py')
SOCK = '/run/' + NAME + '-pam.sock'
UNIT = NAME + '-pam'
PROFILE = Path('/etc/pam.d') / NAME
BACKEND = PROFILE.with_name(NAME + '-local')
SYSTEM = Path('/etc/systemd/system')
TESTER = '/usr/bin/pamtester'


def identity():
    user = pwd.getpwnam(USER)
    if not (0 < user.pw_uid < 1000 and user.pw_gid > 0
            and user.pw_shell in ('/bin/false', '/usr/sbin/nologin', '/sbin/nologin')
            and set(os.getgrouplist(USER, user.pw_gid)) == {user.pw_gid}):
        raise ValueError('CONTA DE SERVIÇO INCOMPATÍVEL')
    return user.pw_uid


def trusted(path):
    info = path.lstat()
    if info.st_uid or info.st_mode & 0o022 or not stat.S_ISREG(info.st_mode):
        raise ValueError('ARQUIVO INSEGURO')
    for parent in path.parents:
        info = parent.lstat()
        if info.st_uid or info.st_mode & 0o022 or not stat.S_ISDIR(info.st_mode):
            raise ValueError('DIRETÓRIO INSEGURO')


def managed(name):
    if not re.fullmatch(r'[a-z_][a-z0-9_-]{0,31}', name):
        return False
    u = pwd.getpwnam(name)
    if (u.pw_name != name or u.pw_uid < 1000 or u.pw_gid < 1000
            or grp.getgrgid(u.pw_gid).gr_name != name
            or set(os.getgrouplist(name, u.pw_gid)) != {u.pw_gid}):
        return False
    mark = re.fullmatch(r'TurboScript-v1 (\d{4}-\d\d-\d\d) ativa', u.pw_gecos)
    return (bool(mark) and bool(re.fullmatch(r'ts_[a-z][a-z0-9_-]{0,23}', name))
            and u.pw_shell == '/usr/sbin/nologin' and u.pw_dir == '/nonexistent'
            and datetime.date.fromisoformat(mark[1]) > datetime.datetime.utcnow().date())


def client():
    name = os.environ['PAM_USER'].encode('ascii')
    secret = sys.stdin.buffer.read(513).removesuffix(b'\0')
    if (os.getuid() != identity() or os.environ.get('PAM_SERVICE') != NAME
            or os.environ.get('PAM_TYPE') != 'auth' or len(name) > 32):
        return False
    with socket.socket(socket.AF_UNIX) as conn:
        conn.settimeout(10)
        conn.connect(SOCK)
        conn.sendall(name + b'\0' + secret)
        conn.shutdown(socket.SHUT_WR)
        return conn.recv(2) == b'1'


def verify(conn):
    conn.settimeout(4)
    _, uid, _ = struct.unpack('3i', conn.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12))
    if uid != identity():
        return False
    with conn.makefile('rb') as incoming:
        data = incoming.read(546)
    raw, secret = data.split(b'\0', 1)
    name = raw.decode('ascii')
    if not 0 < len(secret) < 512 or any(c in secret for c in (b'\0', b'\r', b'\n')):
        return False
    if not managed(name):
        return False
    trusted(BACKEND)
    if BACKEND.read_bytes() != LOCAL:
        return False
    result = subprocess.run([TESTER, BACKEND.name, name, 'authenticate', 'acct_mgmt'],
                            input=secret + b'\n', stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL, timeout=7, env={'LC_ALL':'C'})
    return result.returncode == 0 and managed(name)


LOCAL = b'auth required pam_unix.so\naccount required pam_unix.so\n'
# O validador exige authenticate e acct_mgmt antes de aceitar a senha.
PUBLIC = f"""auth required pam_exec.so quiet expose_authtok /usr/bin/python3 -I -B {APP} cliente
account required pam_succeed_if.so quiet uid >= 1000
"""
LISTENER = f"""[Socket]
ListenStream={SOCK}
SocketUser={USER}
SocketMode=0600
Accept=yes
MaxConnections=8
RemoveOnStop=yes
[Install]
WantedBy=sockets.target
"""
WORKER = f"""[Service]
ExecStart=/usr/bin/python3 -I -B {APP} validar
StandardInput=socket
StandardOutput=null
StandardError=null
LimitCORE=0
RuntimeMaxSec=12
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
PrivateDevices=yes
RestrictAddressFamilies=AF_UNIX
CapabilityBoundingSet=
"""


def install():
    if os.getuid() or not os.access(TESTER, os.X_OK):
        raise ValueError('USE ROOT E INSTALE O PACOTE PAMTESTER')
    trusted(Path(TESTER))
    files = {APP: Path(__file__).read_bytes(), BACKEND: LOCAL,
             SYSTEM / (UNIT + '.socket'): LISTENER.encode(),
             SYSTEM / (UNIT + '@.service'): WORKER.encode(), PROFILE: PUBLIC.encode()}
    for path, data in files.items():
        if os.path.lexists(path):
            trusted(path)
            if path.read_bytes() != data:
                raise ValueError('PRESERVADO ARQUIVO DIFERENTE ' + str(path))
    try:
        identity()
    except KeyError:
        subprocess.run(['/usr/sbin/useradd', '--system', '-M', '-U', '-d', '/nonexistent',
                        '-s', '/usr/sbin/nologin', USER], check=True)
        identity()
    for path, data in files.items():
        if path == PROFILE:
            subprocess.run(['systemctl', 'daemon-reload'], check=True)
            subprocess.run(['systemctl', 'enable', '--now', UNIT + '.socket'], check=True)
            subprocess.run(['systemctl', 'is-active', '--quiet', UNIT + '.socket'], check=True)
        if not path.exists():
            with tempfile.NamedTemporaryFile(dir=path.parent) as temp:
                temp.write(data)
                temp.flush()
                os.fchmod(temp.fileno(), 0o644)
                os.link(temp.name, path)
        trusted(path)
    print('PERFIL INSTALADO •', PROFILE)


if __name__ == '__main__':
    if sys.argv[1:] == ['instalar']:
        install()
    elif sys.argv[1:] == ['cliente']:
        try:
            sys.exit(0 if client() else 1)
        except Exception:
            sys.exit(1)
    elif sys.argv[1:] == ['validar']:
        with socket.fromfd(0, socket.AF_UNIX, socket.SOCK_STREAM) as peer:
            try:
                ok = verify(peer)
            except Exception:
                ok = False
            peer.sendall(b'1' if ok else b'0')
    else:
        sys.exit('USE instalar')
