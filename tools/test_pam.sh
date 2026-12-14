set -eu
test -f /.dockerenv
test -e /work/descartavel
cd /work
python3 -B - <<'PY'
import pam_btun as p, os, subprocess as sp, socket, sys, secrets, threading, pwd
run=lambda *args:sp.run(args, check=True)
run('useradd','-r','-U','-M','-s','/usr/sbin/nologin',p.USER)
for f,data in [(p.APP,open('pam_btun.py','rb').read()),(p.PROFILE,p.PUBLIC.encode()),(p.BACKEND,p.LOCAL)]:
    f.write_bytes(data)
name='ts_cliente'
gh=p.NAME.startswith('turbogh')
run('useradd','-M','-U','-s','/bin/false' if gh else '/usr/sbin/nologin','-d','/nonexistent','-c','TurboGH' if gh else 'TurboScript-v1 2099-01-01 ativa',name)
if gh:
    path=p.Path('/etc/adm-lite/userDIR')/name
    path.parent.mkdir(parents=True)
    path.write_text(f'uid: {pwd.getpwnam(name).pw_uid}\ndata: 2099-01-01\n')
secret=secrets.token_hex(16)
sp.run(['chpasswd'],input=f'{name}:{secret}\n'.encode(),check=True)
listener=socket.socket(socket.AF_UNIX)
listener.bind(p.SOCK)
os.chown(p.SOCK,p.identity(),-1)
os.chmod(p.SOCK,0o600)
listener.listen()
def worker():
    while True:
        conn,_=listener.accept()
        with conn:
            sp.run([sys.executable,'-I','-B',str(p.APP),'validar'],stdin=conn,check=True)
threading.Thread(target=worker,daemon=True).start()
def test(label,user,pw,allowed):
    proc=sp.run(['runuser','-u',p.USER,'--',p.TESTER,p.NAME,user,'authenticate','acct_mgmt'],input=(pw+'\n').encode(),timeout=15)
    assert (proc.returncode==0)==allowed,label
    print('OK',label,flush=True)
test('válida',name,secret,True)
test('incorreta',name,secret+'x',False)
test('root','root',secret,False)
run('passwd','-l',name)
test('bloqueada',name,secret,False)
run('passwd','-u',name)
run('chage','-E','2000-01-01',name)
test('expirada',name,secret,False)
run('chage','-E','2099-01-01',name)
test('renovada',name,secret,True)
run('usermod','-c','externo',name)
test('externa',name,secret,False)
PY
