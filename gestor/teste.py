"""Validação local em um contêiner descartável, sem acesso à rede."""
import hashlib
import secrets
from unittest.mock import patch
from pathlib import Path
import pwd
import subprocess
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import turboscript as t


class Gestor(unittest.TestCase):
    def test_entrada(self):
        for n in ['root', 'ts_', '-admin', 'ts_../fora', 'ts_joao:0', 'ts_m\n', 'ts_'+'a'*30]:
            self.assertRaises(t.Falha, t.nome_valido, n)
        for dias in (0, -1, 9999):
            self.assertRaises(t.Falha,t.validade,dias)
        self.assertEqual(len(t.catalogo(t.MANIFESTO)),32)
        self.assertRaises(ValueError, t.catalogo, t.MANIFESTO+b'!')

    def test_diagnostico(self):
        tela = t.painel(t.valores(), False)
        self.assertIn('GERIR USUÁRIOS',tela)
        self.assertNotIn('SIMULAÇÃO',tela)
        self.assertNotIn('VMESS',tela)
        self.assertIn('DISCO',t.diagnostico('1'))
        self.assertIn('SWAP',t.diagnostico('2'))

    def test_navegacao(self):
        processo = subprocess.run([sys.executable, '-I', '-B', t.__file__], text=True,
            input='1\n4\n\n0\n2\n1\n\n00\n10\n1\n\n0\n0\n',
            capture_output=True, timeout=12, check=True)
        self.assertIn('DISCO /',processo.stdout)
        self.assertIn('SHA-256 LOCAL',processo.stdout)

    def test_servicos(self):
        with patch.object(t,'unidade',return_value={'LoadState':'loaded','ActiveState':'active'}), \
             patch.object(t,'comando') as cmd, patch.object(t,'ler',return_value='0'):
            self.assertIn('CONSULTA', t.gerenciar('1'))
            self.assertEqual(t.gerenciar('4'), t.CANCELADO)
            cmd.assert_not_called()
        self.assertRaises(KeyError,t.gerenciar,'../../../')

    def test_arquivos(self):
        self.assertEqual(t.verificar(Path('/nao-existe'))[:5], 'PASTA')
        self.assertRaises(t.Falha, t.localizar,'root')


class Protocolos(unittest.TestCase):
    def test_catalogo(self):
        with patch.object(t.os, 'uname') as uname:
            uname.return_value.machine = 'aarch64'
            self.assertEqual(t.artefato('30')[0], 'HCR-arm64')
            self.assertEqual(t.artefato('31')[0], 'btun-server-arm64')
            uname.return_value.machine = 'x86_64'
            for k in t.MODULOS:
                self.assertIn(k, t.GRUPOS['8'][1])
                self.assertIn(k, t.GRUPOS['9'][1])
                self.assertRaises(t.Falha, t.validar_binario, k, b'alterado')

    def test_hcr(self):
        with patch.object(t,'unidade',return_value={'ActiveState':'active'}) as estado, patch.object(t,'conferir_servico'), patch.object(t,'baixar',return_value=b'invalido') as baixar, patch.object(t,'confirmar',return_value=True):
            self.assertRaises(t.Falha,t.atualizar_hcr)
            baixar.assert_not_called()
            estado.return_value={'ActiveState':'inactive'}
            self.assertRaisesRegex(t.Falha,'SHA-256',t.atualizar_hcr)

    def test_apt_config(self):
        self.assertEqual(set(t.CONFIG_APT),{k for k,v in t.SERVICOS.items() if v[2]})
        with t.tempfile.TemporaryDirectory() as tmp,patch.object(t,'administrador'), \
             patch.object(t,'comando',return_value='install ok installed 1.2.3'), \
             patch.object(t,'verificar_ubuntu'),patch.object(t,'confirmar',return_value=False):
            arq=Path(tmp)/'config.json'
            arq.write_text('{"password":"sigilo"}')
            from types import SimpleNamespace
            info=SimpleNamespace(st_uid=0,st_mode=0o100600,st_size=arq.stat().st_size)
            with patch.dict(t.CONFIG_APT,{'10':(str(arq),)}),patch.object(Path,'stat',return_value=info):
                resultado=t.revisar_pacote('10')
                self.assertIn('JSON VÁLIDO',resultado)
                self.assertNotIn('sigilo',resultado)
                arq.write_text('{')
                self.assertRaises(t.Falha,t.revisar_pacote,'10')
            self.assertEqual(t.reconfigurar_pacote('29'),t.CANCELADO)
            self.assertRaises(t.Falha,t.reconfigurar_pacote,'1')

    def test_apt_reconfigurar(self):
        with patch.object(t,'administrador'),patch.object(t,'verificar_ubuntu'), \
             patch.object(t,'confirmar',return_value=True),patch.object(t,'comando') as cmd, \
             patch.object(t,'unidade',return_value={'LoadState':'loaded','ActiveState':'failed'}):
            self.assertRaises(t.Falha,t.reconfigurar_pacote,'29')
            cmd.assert_called_once_with('/usr/sbin/dpkg-reconfigure','-f','readline','nginx',interativo=True)

    def test_slowdns(self):
        modelo=t.modelo('34',5300,22,'NS.Example.Test.')
        self.assertEqual(t.dominio_unidade(modelo),'ns.example.test')
        self.assertIn(b'-udp 127.0.0.1:5300',modelo)
        self.assertIn(b'${CREDENTIALS_DIRECTORY}/key',modelo)
        self.assertNotIn(b'0.0.0.0',modelo)
        for zona in ('x','n..test','-x.test','x.test\nUser=root','192.0.2.1','a'*64+'.test'):
            self.assertRaises(t.Falha,t.modelo,'34',5300,22,zona)
        with patch.object(t,'escutando',return_value=True) as escuta:
            self.assertTrue(t.escuta_modulo('34','9',5300))
            escuta.assert_called_once_with('9',5300,udp=True)

    def test_chaves_dns(self):
        with t.tempfile.TemporaryDirectory() as tmp,patch.object(t,'PASTA',Path(tmp)),patch.object(t,'seguro'):
            chave=t.chave_dns(True)
            self.assertEqual(len(chave),64)
            self.assertEqual(chave,t.chave_dns(True))
            arq=Path(tmp)/'slowdns.key'
            self.assertNotEqual(chave,arq.read_text().strip())
            self.assertEqual(arq.stat().st_mode & 0o777,0o600)
            # Vetor X25519 do RFC 7748.
            arq.write_text('77076d0a7318a57d3c16c17251b26645df4c2f87ebc0992ab177fba51db92c2a')
            self.assertEqual(t.chave_dns(),'8520f0098930a754748b7ddcb43ef75a0dbf3a0d26381af4eba4a98eaa9b4e6a')
            arq.chmod(0o644)
            self.assertRaises(t.Falha,t.chave_dns)

    def test_rotas(self):
        t.verificar_rotas([{'dst':'default'},{'dst':'192.168.0.0/16'}])
        for rede in ('10.0.0.0/8','10.77.0.0/16','10.77.1.0/24','10.77.0.1'):
            self.assertRaises(t.Falha,t.verificar_rotas,[{'dst':rede}])

    def test_tun_cancelar(self):
        with patch.object(t,'administrador'), patch.object(t,'base_btun'), patch.object(t.Path,'exists',return_value=False), \
             patch.object(t.pwd,'getpwnam',side_effect=KeyError), patch.object(t,'comando',return_value='[]') as cmd, \
             patch.object(t,'ler',return_value=''):
            self.assertEqual(t.preparar_tun(),t.CANCELADO)
            cmd.assert_called_once_with('/usr/sbin/ip','-j','-4','route','show','table','all')

    def test_tun_reverter(self):
        from types import SimpleNamespace
        conta=SimpleNamespace(pw_uid=100,pw_gid=100,pw_shell='/usr/sbin/nologin')
        with patch.object(t,'administrador'), patch.object(t,'base_btun'), patch.object(t.Path,'exists',return_value=False), \
             patch.object(t.pwd,'getpwnam',return_value=conta), patch.object(t.Path,'read_text',return_value='100'), \
             patch.object(t,'comando',side_effect=['[]','',t.Falha('erro'),'']) as cmd, patch.object(t,'ler',return_value='s'):
            self.assertRaises(t.Falha,t.preparar_tun)
            cmd.assert_called_with('/usr/sbin/ip','tuntap','del','dev','tsbtun0','mode','tun')

    def test_modelos(self):
        for k in ['13','14','30','32','33']:
            config = t.modelo(k, 8080, 22)
            self.assertIn(b'User=ts-btun' if k=='33' else b'DynamicUser=yes',config)
            self.assertIn(b'127.0.0.1:8080',config)
            self.assertNotIn(b'0.0.0.0',config)
            for porta in (0, 80, 65536, '8080\\nUser=root'):
                self.assertRaises(t.Falha,t.modelo,k,porta,22)
        self.assertRaises(t.Falha,t.modelo,'13',8080,8080)
        self.assertRaises(t.Falha,t.modelo,'31',8080,22)

    def test_btun_ausente(self):
        with patch.object(t,'unidade',return_value={'LoadState':'not-found'}), patch.object(t,'comando') as cmd:
            self.assertIn('PRÉVIA', t.gerenciar('31'))
            cmd.assert_not_called()

    def test_instalacao(self):
        with t.tempfile.TemporaryDirectory() as pasta, patch.object(t,'PASTA',Path(pasta)/'lib'), \
             patch.object(t,'UNIDADES',Path(pasta)), patch.object(t,'administrador'), patch.object(t,'seguro'), \
             patch.object(t,'ler',side_effect=['8080','','s']*3), patch.object(t,'porta_livre'), patch.object(t,'baixar',return_value=b'teste'), \
             patch.object(t,'artefato',return_value=('nome',hashlib.sha256(b'teste').hexdigest())), \
             patch.object(t,'unidade') as unidade, patch.object(t,'comando') as cmd:
            arquivo = t.PASTA/'bilola-server'
            nome = t.MODULOS['13'][2]
            config = Path(pasta)/nome
            ausente = {'LoadState':'not-found'}
            ativo = dict(LoadState='loaded', FragmentPath=str(config), Id=nome, NeedDaemonReload='no',
                         ExecStart='{ path=' + str(arquivo) + ' ; argv[]=... }')
            unidade.side_effect = [ausente, ausente, ativo]
            cmd.side_effect = [t.Falha('falha'), '', '']
            self.assertRaises(t.Falha,t.preparar,'13')
            self.assertFalse(arquivo.exists() or config.exists())
            self.assertIn('INSTALADO',t.preparar('13'))
            self.assertRaises(t.Falha,t.preparar,'13')
            self.assertRaises(t.Falha,t.conferir_servico,'13',dict(ativo,DropInPaths='/extra'))
            config.write_bytes(config.read_bytes()+b'User=root')
            self.assertRaises(t.Falha,t.conferir_servico,'13',ativo)
            self.assertEqual(arquivo.read_bytes(),b'teste')

    def test_diagnostico_sem_alteracoes(self):
        with patch.object(t.Path,'is_dir',return_value=True), patch.object(t,'unidade',
                return_value={'LoadState':'not-found','ExecStart':'dado-privado'}) as unidade, \
             patch.object(t,'requisitos_btun',side_effect=t.Falha('TUN AUSENTE')), \
             patch.object(t,'comando') as cmd, patch.object(t,'baixar') as baixar:
            texto=t.diagnostico('7')
            self.assertIn('TUN AUSENTE',texto)
            self.assertNotIn('dado-privado',texto)
            self.assertEqual(unidade.call_count,len(t.SERVICOS))
            cmd.assert_not_called()
            baixar.assert_not_called()

    def test_escuta_real(self):
        import os
        import socket
        for udp in (False,True):
            with socket.socket(type=socket.SOCK_DGRAM if udp else socket.SOCK_STREAM) as sock:
                sock.bind(('127.0.0.1',0))
                if not udp:
                    sock.listen()
                local=sock.getsockname()[1]
                self.assertTrue(t.escutando(str(os.getpid()),local,udp))
                self.assertFalse(t.escutando('99999999',local,udp))
                self.assertRaises(t.Falha,t.porta_livre,'33',local)

    def test_tls_local(self):
        with t.tempfile.TemporaryDirectory() as tmp, patch.object(t,'PASTA',Path(tmp)), patch.object(t,'seguro'):
            t.certificado_local(True)
            key=t.PASTA/'xhttp.key'
            anterior=key.read_bytes()
            t.certificado_local(True)
            self.assertEqual(key.read_bytes(),anterior)
            key.chmod(0o644)
            self.assertRaises(t.Falha,t.certificado_local)
            self.assertIn(b'--tls-key ${CREDENTIALS_DIRECTORY}/key',t.modelo('14',8443,22))

    def test_btun_local(self):
        unit=t.modelo('33',7301)
        self.assertIn(b'--udp-listen 127.0.0.1:7301',unit)
        self.assertIn(b'--auth pam --pam-service turboscript-btun',unit)
        self.assertNotIn(b'CAP_NET_ADMIN',unit)
        with patch.object(t,'administrador'), patch.object(t,'baixar') as baixar, \
             patch.object(t,'requisitos_btun',side_effect=t.Falha):
            self.assertRaises(t.Falha,t.preparar,'33')
            baixar.assert_not_called()

    def test_alteracao_e_remocao(self):
        with t.tempfile.TemporaryDirectory() as tmp, patch.object(t,'UNIDADES',Path(tmp)), \
             patch.object(t,'PASTA',Path(tmp)), patch.object(t,'administrador'), patch.object(t,'seguro'), \
             patch.object(t,'validar_binario',return_value='OK'), patch.object(t,'porta_livre'), \
             patch.object(t,'ler',side_effect=['9090','','s','9090','','s','s','s']), \
             patch.object(t,'unidade') as unidade, patch.object(t,'comando') as cmd:
            _,nome,servico=t.MODULOS['13']
            caminho,binario=Path(tmp)/servico,Path(tmp)/nome
            binario.write_bytes(b'fixture')
            binario.chmod(0o755)
            original=t.modelo('13',8080,22)
            caminho.write_bytes(original)
            estado=dict(LoadState='loaded',ActiveState='inactive',UnitFileState='disabled',
                        FragmentPath=str(caminho),Id=servico,NeedDaemonReload='no',
                        ExecStart='{ path='+str(binario)+' ; argv[]=... }')
            unidade.return_value=estado
            cmd.side_effect=[t.Falha('reload'), '']
            self.assertRaises(t.Falha,t.modificar,'13','editar')
            self.assertEqual(original,caminho.read_bytes())
            cmd.side_effect=None
            self.assertIn('ATUALIZADAS',t.modificar('13','editar'))
            self.assertEqual(t.modelo('13',9090,22),caminho.read_bytes())
            unidade.return_value=dict(estado,ActiveState='active')
            self.assertRaises(t.Falha,t.modificar,'13','remover')
            self.assertTrue(caminho.exists())
            unidade.side_effect=[estado,estado,{'LoadState':'not-found'}]
            self.assertIn('REMOVIDO',t.modificar('13','remover'))
            self.assertFalse(caminho.exists() or binario.exists())

    def test_pacotes_e_ssh(self):
        with patch.object(t,'unidade',return_value={'LoadState':'not-found'}), patch.object(t,'comando') as cmd:
            for chave in ('1','2'):
                self.assertIn('CONSULTA',t.gerenciar(chave))
                self.assertNotIn(chave,t.GRUPOS['8'][1])
            self.assertIn('EXISTENTES',t.gerenciar('9'))
            cmd.assert_not_called()

    def test_acao(self):
        with patch.object(t,'administrador'), patch.object(t,'conferir_servico'), patch.object(t,'verificar_escuta',return_value='ATIVO'), \
             patch.object(t,'unidade',return_value=dict(LoadState='loaded',ActiveState='active')), \
             patch.object(t,'ler',side_effect=['1','n','1','s']), patch.object(t,'comando') as cmd:
            self.assertEqual(t.gerenciar('30'),t.CANCELADO)
            cmd.assert_not_called()
            self.assertIn('ATIVO',t.gerenciar('30'))
            cmd.assert_called_once_with('/usr/bin/systemctl','start','turboscript-hcr.service')


class Pontes(unittest.TestCase):
    def test_unidades_locais(self):
        for chave in ('7','17'):
            dados = t.LOCAIS[chave]
            self.assertIn('VERIFICADO', t.validar_binario(chave,dados))
            self.assertRaises(t.Falha,t.validar_binario,chave,dados+b'!')
            self.assertRaises(t.Falha,t.modelo,chave,8080,8080)
            unidade = t.modelo(chave,8080,22)
            self.assertIn(b'DynamicUser=yes',unidade)
            self.assertIn(b'127.0.0.1:8080 127.0.0.1:22',unidade)
            self.assertNotIn(b'0.0.0.0',unidade)
            self.assertIn(chave,t.GRUPOS['9'][1])

    def exercitar(self, chave):
        import socket
        import socketserver
        import threading
        import time

        class Eco(socketserver.BaseRequestHandler):
            def handle(self):
                self.request.settimeout(3)
                while True:
                    dados=self.request.recv(4096)
                    if not dados:
                        break
                    self.request.sendall(dados)

        class Servidor(socketserver.ThreadingTCPServer):
            daemon_threads = True

        host='127.0.0.1'
        with Servidor((host,0),Eco) as servidor, t.tempfile.TemporaryDirectory() as tmp:
            threading.Thread(target=servidor.serve_forever,daemon=True).start()
            self.addCleanup(servidor.shutdown)
            with socket.socket() as s:
                s.bind((host,0))
                local=s.getsockname()[1]
            path=Path(tmp)/t.MODULOS[chave][1]
            path.write_bytes(t.LOCAIS[chave])
            path.chmod(0o755)
            args=[str(path), f'{host}:{local}', f'{host}:{servidor.server_address[1]}']
            with subprocess.Popen(args, start_new_session=True) as proc:
                try:
                    for _ in range(80):
                        if proc.poll() is not None or t.escutando(str(proc.pid),local):
                            break
                        time.sleep(.05)
                    self.assertTrue(t.escutando(str(proc.pid),local))
                    mensagem=b'TurboScript\x00\xff'
                    if chave=='7':
                        with socket.create_connection((host,local),timeout=4) as cliente:
                            cliente.sendall(mensagem)
                            cliente.shutdown(socket.SHUT_WR)
                            self.assertEqual(cliente.makefile('rb').read(),mensagem)
                    else:
                        from websocket import create_connection
                        ws=create_connection(f'ws://{host}:{local}/',timeout=5)
                        try:
                            ws.send_binary(mensagem)
                            resposta=b''
                            while len(resposta)<len(mensagem):
                                parte=ws.recv()
                                self.assertTrue(parte)
                                resposta+=parte
                            self.assertEqual(resposta,mensagem)
                        finally:
                            ws.close()
                finally:
                    if proc.poll() is None:
                        proc.terminate()
                        try:
                            proc.wait(timeout=3)
                        except subprocess.TimeoutExpired:
                            proc.kill()

    def test_tcp_local(self):
        self.exercitar('7')

    @unittest.skipUnless(Path('/usr/bin/websockify').exists(),'Requer Websockify do Ubuntu')
    def test_websocket_local(self):
        self.exercitar('17')


@unittest.skipUnless(Path('/.dockerenv').exists() and Path('/work/ambiente-descartavel').exists(),
                     'Exige o contêiner descartável de CI')
class Integracao(unittest.TestCase):
    def test_instalar(self):
        self.assertFalse(t.existe(t.ALVO))
        self.assertFalse(t.existe(t.ATALHO))
        t.ATALHO.write_text('menu preexistente')
        t.instalar('instalar')
        self.assertEqual(t.ATALHO.read_text(),'menu preexistente')
        t.instalar('remover')
        self.assertEqual(t.ATALHO.read_text(),'menu preexistente')
        t.ATALHO.unlink()
        t.instalar('instalar')
        self.assertTrue(t.atalho_nosso())
        self.assertEqual(subprocess.check_output([str(t.ATALHO),'--versao'],text=True).strip(),t.VERSAO)
        anterior = t.ALVO.read_bytes()+b'\n# versao anterior\n'
        t.ALVO.write_bytes(anterior)
        t.instalar('instalar')
        self.assertEqual(t.ANTERIOR.read_bytes(), anterior)
        t.instalar('restaurar')
        self.assertEqual(t.ALVO.read_bytes(),anterior)
        t.instalar('remover')
        self.assertFalse(t.existe(t.ATALHO))
        self.assertFalse(t.existe(t.ALVO))

    def test_conta(self):
        nome = 'ts_validacao'
        pam = Path('/etc/pam.d/common-password')
        antes = hashlib.sha256(pam.read_bytes()).digest()
        t.criar(nome, 30)
        self.assertIn('BLOQUEADA',t.estado(nome))
        self.assertRaises(t.Falha,t.criar,nome,1)
        self.assertRaises(t.Falha,t.alterar,nome,'liberar')
        t.alterar(nome,'renovar',15)
        t.alterar(nome,'somar',5)
        self.assertEqual(t.localizar(nome),(t.validade(20),'bloqueada'))
        self.assertRaises(t.Falha,t.alterar,'root','bloquear')
        # Senha aleatória efêmera apenas no contêiner, nunca passada por argumento ou log.
        subprocess.run(['/usr/sbin/chpasswd'], input=nome+':'+secrets.token_urlsafe(32)+'\n',
                       text=True, capture_output=True, check=True)
        self.assertIn('ATIVA',t.alterar(nome,'liberar'))
        self.assertEqual(t.localizar(nome),(t.validade(20),'ativa'))
        def expiracao():
            return next(l.split(':',1)[1].strip() for l in t.comando('/usr/bin/chage','-l',nome).splitlines()
                        if l.startswith('Account expires'))
        self.assertEqual(expiracao(),t.validade(20).strftime('%b %d, %Y'))
        self.assertIn('BLOQUEADA',t.alterar(nome,'bloquear'))
        self.assertEqual(expiracao(),'Jan 02, 1970')
        t.alterar(nome,'remover')
        self.assertRaises(KeyError,pwd.getpwnam,nome)
        self.assertEqual(antes,hashlib.sha256(pam.read_bytes()).digest())


if __name__ == '__main__':
    unittest.main(verbosity=2)
