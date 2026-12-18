#!/usr/bin/python3 -IB
# TurboScript | gestor local v1
"""Gerenciador local de VPS para Linux. Não executa os módulos legados."""
from datetime import date, timedelta, datetime, timezone
import grp
import pwd
import stat
import subprocess
import tempfile
LOCAIS = {'7': b'#!/usr/bin/python3 -IB\n"""Ponte TCP local com um \xc3\xbanico destino configurado pelo administrador."""\nimport asyncio\nimport sys\n\nLOCAL = \'127.0.0.1\'\n\n\nasync def copiar(origem, destino):\n    while True:\n        parte = await asyncio.wait_for(origem.read(65536), 600)\n        if not parte:\n            if destino.can_write_eof():\n                destino.write_eof()\n            return\n        destino.write(parte)\n        await asyncio.wait_for(destino.drain(), 30)\n\n\nasync def atender(leitor, cliente, porta):\n    servidor = None\n    tarefas = []\n    try:\n        resposta, servidor = await asyncio.wait_for(asyncio.open_connection(LOCAL, porta), 5)\n        tarefas = [asyncio.create_task(copiar(leitor, servidor)),\n                   asyncio.create_task(copiar(resposta, cliente))]\n        await asyncio.gather(*tarefas)\n    except (OSError, asyncio.TimeoutError):\n        pass\n    finally:\n        for tarefa in tarefas:\n            tarefa.cancel()\n        await asyncio.gather(*tarefas, return_exceptions=True)\n        cliente.close()\n        if servidor:\n            servidor.close()\n\n\nasync def iniciar(origem, destino):\n    servidor = await asyncio.start_server(lambda r,w: atender(r,w,destino), LOCAL, origem)\n    async with servidor:\n        await servidor.serve_forever()\n\n\nif __name__ == \'__main__\':\n    origem, destino = (int(arg.removeprefix(LOCAL+\':\')) for arg in sys.argv[1:])\n    if not 1024 <= origem <= 65535 or not 1 <= destino <= 65535 or origem == destino:\n        sys.exit(\'PORTAS INV\xc3\x81LIDAS\')\n    asyncio.run(iniciar(origem, destino))\n', '17': b'#!/usr/bin/python3 -IB\n"""Inicia o Websockify da distribui\xc3\xa7\xc3\xa3o somente com os dois endere\xc3\xa7os locais."""\nimport os\nimport re\nimport sys\n\nenderecos = sys.argv[1:]\nif len(enderecos) != 2 or not all(re.fullmatch(r\'127\\.0\\.0\\.1:[1-9][0-9]{0,4}\', x) for x in enderecos):\n    sys.exit(\'ENDERE\xc3\x87O INV\xc3\x81LIDO\')\norigem, destino = (int(x.split(\':\')[1]) for x in enderecos)\nif not 1024 <= origem <= 65535 or destino > 65535 or origem == destino:\n    sys.exit(\'PORTAS INV\xc3\x81LIDAS\')\nos.execv(\'/usr/bin/python3\', [\'python3\',\'-IB\',\'/usr/bin/websockify\',*enderecos])\n'}
import hashlib
import os
from pathlib import Path
import re
import shutil
import sys
import time

MANIFESTO = b'2f295eb2e8697878dd1c0b429a81f8b2c95d76bf6c57082db122979bdb24e016  SlowDNS-amd64\n61c29d08ed868ff157f30e8285537b43c24bd155330c8c628c2636430c78c79d  SlowDNS-arm64\n6e51d7e74b2cb789497de779735a9f0e1910f09215cc8bba00063aa396f5debf  UserAll-amd64\ne5370fb3b1372a2a0fedc927285c6745421a88cc8920cbd1094fb6940f4b7c61  UserAll-arm64\n3a708d82a8c75293cc7e11daabc0d21bddd7387454a94271f47f088cafe990d3  atoken_setup-amd64\n37b331ed32cd5ffbd17e572875b4d3d7630d1c638a1eb0eb193014a7b5dc8a2f  atoken_setup-arm64\n48832133b7bdff20261bac41713e3ea231404b85764c1143d2095311867fb43f  badvpn-udpgw-amd64\n7118dba18494229f7455eb7c099871118de418dbfdd22da2cba98daf5ebf8642  badvpn-udpgw-arm64\n25bc643324603f771f96ccae8f06cfaad34723c2a810bb2ce75311b71aa64ba4  bhttp-smoke-amd64\n6d996561223ee8e6806f02580ddcbc0788d99d25613fe0413126b1a5da502493  bhttp-smoke-arm64\ne7315241cca11acc2c483604f94ea80905248fc5a751954eec67497cb7f7e82b  bilola-server-amd64\n50ddb78a0c1378edb788ce91875754a3acf84d12c4dcbc7044f9d31f6488eede  bilola-server-arm64\n2da943f40b61b2e67fd74abbd387169bef1a14688cd9037d4646838f57039c39  bilola-xhttp-server-amd64\n7f58f2adbe8ae5386860706925d650e84aefbca555d4396e0210ab25c88e90a6  bilola-xhttp-server-arm64\nc09f7570d6c1928fb6fa122f48245ff221ec4e24ff6ef70c6a069d546341df5a  btun-server-amd64\na849319b6307915f314de2a7e9a493739615c59847a665ab01f662deb4d265ab  btun-server-arm64\n940258005cfd86dc78c685abbd9818af151b45b3d2dfac5396d773042e6f89d9  certgen-amd64\ne88719c0ab4b7207dfed17bd30921ea8edcaff7fc4a187a20402029b232a9e72  certgen-arm64\n85e35ea6e45e823a0672b337e071f5dd21278e98dc6095959ee1c138ef73e3dd  checkUser-amd64\n68a66ed49750965680315a60ce05260cdbb77c2b86b3a80938844cb4855fa085  hcr-server-amd64\n0433220f99ee6dd0419dad7b61ea83989ed71ae04a48ec28cc4fb1229d36d85a  out-amd64\n3761b1dac7c0b79fd9493c356cf35228266565a125bd4027b9840c0792316199  out-arm64\n11cc4357d893ccfc7489c9780ae08578680d2d8539ed175ea2e20ff3ad5f71d9  outros-badvpn-udpgw-amd64\n833ca436579961a4a17944d90246a9dcc67a99c17a1f23579aa2393f0029fcc4  psiphond-amd64\n13bd1d6e16b52a039c24af48943506bb35024d95df02ecdfa914ad181ac59b01  rDNS-amd64\nae5ebf6fd6a1af73cda7c952412434b4e0128a70376bd504cf0a75e6393d345b  rDNS-arm64\n2a1b5584c7947feb5a02e847e09795751024f63ce7137a353c2b9c2a4282d636  udp-amd64\nd5801ded27974960494154a9fbb053cef007248dffa0ac7903802a91643430c7  useradd-amd64\n22c18010e3b6236320b3cf9547e9583f3ad10b24bca26e4d07f0c7fdd51c73a0  v2ctl-amd64\nce4b6e8db5e23bce2f22689cda66d80b391aac377ab3fe6bee24affccee08aca  vpn-amd64\n5a8455761fb0d88fed6aac670edce19b28459e90dd177e23e8b9ed68cecc8723  xhttp-smoke-amd64\nb7884d2702fad9dd90c73de237b81a62de7a442f8a87af5c357c2174718809fc  xhttp-smoke-arm64\n'
MODELO = '\x1b[38;5;129m━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\x1b[0m\n\x1b[1;34m {TOP}\x1b[1;31m TOTAL:\x1b[1;32m {mem_total}\x1b[1;34m {TOP} \x1b[1;31m Libre:\x1b[1;32m {mem_free} \x1b[1;34m {TOP} \x1b[1;31m Usada:\x1b[1;32m {mem_used}\x1b[0m\n\x1b[1;34m {TOP}\x1b[1;31m Uso RAM:\x1b[1;32m{mem_used_percent} \x1b[1;34m{TOP}\x1b[1;31m Uso CPU:\x1b[1;32m{cpu_used} \x1b[1;34m {TOP}\x1b[1;31m Cache:\x1b[1;32m {mem_cache}\x1b[0m\n\x1b[38;5;129m━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\x1b[0m\n\x1b[0;35m [\x1b[0;36m1\x1b[0;35m]\x1b[0;31m {flech}{cor[3]} CONTROL USUARIOS (SSH/SSL/DROPBEAR/VMESS) \x1b[0m\n\x1b[0;35m [\x1b[0;36m2\x1b[0;35m]\x1b[0;31m {flech}{cor[3]} HERRAMIENTAS (\x1b[0;34mBad/VPN{_badvpn}{cor[3]}) (\x1b[0;34mTCP-SPEED{_tcpspeed}{cor[3]})\x1b[0m\n\x1b[0;35m [\x1b[0;36m3\x1b[0;35m]\x1b[0;31m {flech}\x1b[0;33m [!]{cor[3]} OPTIMIZAR VPS {_opti}\x1b[0m\n\x1b[0;35m [\x1b[0;36m4\x1b[0;35m]\x1b[0;31m {flech}\x1b[0;33m [!]\x1b[0;31m DESINSTALAR SCRIPT\x1b[0m\n\x1b[0;35m [\x1b[0;36m6\x1b[0;35m]\x1b[0;31m {flech}{cor[3]} CONTADOR ONLINE USERS {VERIFICAR_PID}\x1b[0m\n\x1b[0;35m [\x1b[0;36m7\x1b[0;35m]\x1b[0;31m {flech} \x1b[3;32mHERRAMIENTAS BETA\x1b[0m \x1b[0;33m (#EXPERIMENTAL)\x1b[0m\n\x1b[0;35m [\x1b[0;36m8\x1b[0;35m]\x1b[0;31m {flech}{cor[3]} AUTOINICIAR SCRIPT {_autorun}\x1b[0m\n\x1b[0;35m [\x1b[0;36m9\x1b[0;35m]\x1b[0;31m {flech}{cor[3]} INSTALADOR DE PROTOCOLOS \x1b[0m\n\x1b[38;5;129m━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\x1b[0m\n\x1b[0;35m [\x1b[0;36m10\x1b[0;35m]\x1b[0;31m {flech}\x1b[0;33m [!] \x1b[1;32mACTUALIZAR{cor[3]}  | \x1b[0;35m [\x1b[0;36m0\x1b[0;35m]\x1b[0;31m {flech} \x1b[1;41m[ Salir ]\x1b[0m\x1b[0m\n\x1b[38;5;129m━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\x1b[0m'


def tela(values):
    texto = MODELO
    for chave, valor in values.items():
        texto = texto.replace("{" + chave + "}", valor)
    return texto


HASH = '3e25c713982955d5c5c45fb9f1478396d8d72155733c690142d94aa76c428a1b'
PT = {'Bad/VPN':'BADVPN', 'TCP-SPEED':'TCP', 'Libre': 'LIVRE', 'Usada': 'USADA', 'Uso RAM': 'USO RAM', 'Uso CPU': 'USO CPU',
      'Cache': 'CACHE', 'CONTROL USUARIOS': 'GERIR USUÁRIOS', 'HERRAMIENTAS BETA': 'DIAGNÓSTICOS', 'HERRAMIENTAS': 'FERRAMENTAS', 'DESINSTALAR SCRIPT': 'REMOVER TURBOSCRIPT', 'INSTALADOR DE PROTOCOLOS': 'SERVIÇOS E PROTOCOLOS',
      'OPTIMIZAR VPS': 'MEMÓRIA DA VPS', 'CONTADOR ONLINE USERS': 'USUÁRIOS ONLINE',
      'AUTOINICIAR SCRIPT': 'INÍCIO DOS SERVIÇOS', 'ACTUALIZAR': 'ATUALIZAR', 'Salir': 'SAIR'}
PROC = Path('/proc')


def memoria(texto):
    kb = {k: int(v) for k, v in re.findall(r'^(\w+):\s+(\d+) kB', texto, re.M)}
    total, livre, disponivel = kb['MemTotal'], kb['MemFree'], kb['MemAvailable']
    if not 0 <= livre <= total or not 0 <= disponivel <= total or not total:
        raise ValueError('DADOS DE MEMÓRIA INVÁLIDOS')
    def fmt(n):
        return f'{n/1048576:.1f}G' if n >= 1048576 else f'{n/1024:.0f}M'
    return dict(mem_total=fmt(total), mem_used=fmt(total-disponivel), mem_free=fmt(livre),
                mem_cache=fmt(kb['Cached']), mem_used_percent=f'{1-disponivel/total:.0%}')


def cpu():
    with (PROC / 'stat').open() as f:
        campos = f.readline().split()
    if campos[0] != 'cpu' or len(campos) < 6:
        raise ValueError
    t = list(map(int, campos[1:9]))
    return sum(t), t[3]+t[4]


def valores():
    v = dict(TOP='‣', flech='➮', _opti=' [?]', _autorun=' [?]', _badvpn=' [?]',
             _tcpspeed=' [?]', VERIFICAR_PID=' [?]', cpu_used='?', **{'cor[3]':'\033[1;37m'})
    try:
        v.update(memoria((PROC / 'meminfo').read_text()))
    except (OSError, ValueError, KeyError):
        v.update(dict.fromkeys('mem_total mem_free mem_used mem_cache mem_used_percent'.split(), '?'))
    try:
        a, b = cpu()
        time.sleep(.2)
        c, d = cpu()
        if 0 <= d-b <= c-a and c > a:
            v['cpu_used'] = f'{1-(d-b)/(c-a):.0%}'
    except (OSError, ValueError, IndexError):
        pass
    return v


def painel(v, cor):
    texto = tela(v)
    for es, pt in PT.items():
        texto = texto.replace(es, pt)
    texto = texto.replace('(SSH/SSL/DROPBEAR/VMESS)', '(LINUX / SSH)')
    texto = texto.replace('(#EXPERIMENTAL)', '').replace('BADVPN', 'RAM').replace('TCP', 'CPU')
    texto = texto.replace('RAM [?]', 'RAM ' + v['mem_used_percent']).replace('CPU [?]', 'CPU ' + v['cpu_used'])
    texto = texto.replace(' [?]', '')
    if not cor:
        return re.sub(r'\033\[[0-9;]*m', '', texto)
    return '\033[1m' + texto.replace('\033[0;', '\033[1;').replace('\033[3;', '\033[1;').replace('\033[38;', '\033[1;38;').replace('\033[0m', '\033[0m\033[1m') + '\033[0m'


def catalogo(dados):
    if hashlib.sha256(dados).hexdigest() != HASH:
        raise ValueError('MANIFESTO ALTERADO')
    return dict((nome, digest) for digest, nome in (l.split() for l in dados.decode().splitlines()))


def sessoes(diretorio=Path('/run/systemd/sessions')):
    # Apenas os totais das sessões SSH registradas pelo systemd-logind.
    usuarios = set()
    total = 0
    try:
        for arq in diretorio.iterdir():
            if not arq.name.isalnum() or arq.is_symlink() or not arq.is_file():
                continue
            campos = dict(l.split('=', 1) for l in arq.read_text().splitlines() if '=' in l)
            if campos.get('SERVICE') == 'sshd' and campos.get('STATE') in ('active', 'online'):
                usuarios.add(int(campos['UID']))
                total += 1
    except (OSError, KeyError, ValueError):
        return 'CONTAGEM SSH INDISPONÍVEL NESTE SISTEMA.'
    return f'LOGIND • USUÁRIOS {len(usuarios)} • SESSÕES SSH {total}'


COR = sys.stdout.isatty() and os.getenv('TERM') != 'dumb' and 'NO_COLOR' not in os.environ
REGUA = '━' * 55
INVALIDA = 'OPÇÃO INVÁLIDA.'


def destaque(texto, tom=37):
    if not COR:
        return texto
    return f'\033[1;{tom}m{texto}\033[0m'


def mostrar(texto, tom=37):
    print(destaque(texto, tom))


def ler(rotulo):
    return input(destaque(rotulo + ' ➮ ', 36)).strip()


def limpar():
    if COR:
        print('\033[2J\033[H', end='')


def abrir(titulo):
    limpar()
    mostrar(REGUA, 35)
    mostrar(titulo, 36)
    mostrar(REGUA, 35)



def verificar(pasta):
    if pasta.is_symlink() or not pasta.is_dir():
        return 'PASTA binarios-v1 AUSENTE OU INVÁLIDA NO DIRETÓRIO ATUAL.'
    ok = 0
    erros = []
    arquivos = catalogo(MANIFESTO)
    for nome, esperado in arquivos.items():
        caminho = pasta / nome
        try:
            if not stat.S_ISREG(caminho.lstat().st_mode):
                raise OSError
            fd = os.open(caminho, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
            with os.fdopen(fd, 'rb') as arq:
                info = os.fstat(arq.fileno())
                if not stat.S_ISREG(info.st_mode) or info.st_size > 128*1024**2:
                    raise OSError
                h = hashlib.sha256()
                for bloco in iter(lambda: arq.read(1024**2), b''):
                    h.update(bloco)
                if h.hexdigest() == esperado:
                    ok += 1
                else:
                    erros.append('DIVERGENTE • ' + nome)
        except FileNotFoundError:
            erros.append('AUSENTE • ' + nome)
        except OSError:
            erros.append('NÃO VERIFICADO • ' + nome)
    return '\n'.join([f'SHA-256 • {ok}/{len(arquivos)} ARQUIVOS CONFERIDOS'] + erros)


# Serviços próprios ficam restritos ao loopback. Unidades externas nunca são substituídas.
MODULOS = {
    '7': ('PROXY PYTHON LOCAL', 'ponte.py', 'turboscript-python.service'),
    '17': ('WEBSOCKET LOCAL', 'websocket.py', 'turboscript-websocket.service'),
    '13': ('BHTTP', 'bilola-server', 'turboscript-bhttp.service'),
    '14': ('SSH_XHTTP • TLS', 'bilola-xhttp-server', 'turboscript-xhttp.service'),
    '30': ('HCR', 'hcr-server', 'turboscript-hcr.service'),
    '31': ('BTUN • INSTALAÇÃO EXISTENTE', 'btun-server', 'btun-protocol.service'),
    '33': ('BTUN LOCAL • TUN E PAM', 'btun-server', 'turboscript-btun.service'),
    '34': ('SLOWDNS LOCAL', 'SlowDNS', 'turboscript-slowdns.service'),
    '32': ('BADVPN UDPGW', 'badvpn-udpgw', 'turboscript-udpgw.service'),
}
PASTA = Path('/usr/local/lib/turboscript')
UNIDADES = Path('/etc/systemd/system')
RELEASE = 'https://github.com/PhoenixxZ2023/turboscript/releases/download/binarios-v1/'
LIMITE = 8 * 1024 * 1024


HCR_URL = 'https://github.com/PhoenixxZ2023/TurboGH/releases/download/turbogh-9/HCR-'
HCR_SHA = {'amd64':'573e189d458a2eb0277db7182e5b995b7e0ad1cb56ea39088cdd3aa0de8b3e24', 'arm64':'c1c2f584f1c3ce83623533f560ba5797e0417a367f9a2af70501dfa984b58871'}


def atualizar_hcr():
    def conferir():
        estado = unidade('30')
        conferir_servico('30', estado)
        if estado.get('ActiveState') != 'inactive':
            raise Falha('PARE O HCR ANTES DE ATUALIZAR.')
    conferir()
    if not confirmar('ATUALIZAR SOMENTE O HCR E MANTER AS PORTAS?'):
        return CANCELADO
    dados = baixar('30')
    validar_binario('30', dados)
    conferir()
    destino = PASTA/MODULOS['30'][1]
    with tempfile.TemporaryDirectory(dir=PASTA) as tmp:
        novo = Path(tmp)/'HCR'
        novo.write_bytes(dados)
        novo.chmod(0o755)
        os.replace(novo, destino)
    return 'HCR ATUALIZADO. USE 01 PARA INICIAR.'


def artefato(chave):
    if chave in LOCAIS:
        return MODULOS[chave][1], hashlib.sha256(LOCAIS[chave]).hexdigest()
    arch = {'x86_64':'amd64', 'aarch64':'arm64'}.get(os.uname().machine)
    if chave == '30' and arch in HCR_SHA:
        return 'HCR-'+arch, HCR_SHA[arch]
    nome = MODULOS[chave][1] + '-' + (arch or '?')
    digest = catalogo(MANIFESTO).get(nome)
    if not digest:
        raise Falha('SEM BINÁRIO PUBLICADO PARA ESTA ARQUITETURA.')
    return nome, digest


def validar_binario(chave, dados):
    nome, digest = artefato(chave)
    if len(dados) > LIMITE or hashlib.sha256(dados).hexdigest() != digest:
        raise Falha('SHA-256 DIVERGENTE. OPERAÇÃO INTERROMPIDA.')
    return nome + ' • SHA-256 VERIFICADO'


def baixar(chave):
    if chave in LOCAIS:
        if chave == '17':
            garantir_websocket()
        return LOCAIS[chave]
    import urllib.request
    from http.client import HTTPException
    from urllib.parse import urlsplit

    class GitHub(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            url = urlsplit(newurl)
            if url.scheme != 'https' or url.hostname not in (
                    'github.com', 'release-assets.githubusercontent.com', 'objects.githubusercontent.com'):
                raise Falha('REDIRECIONAMENTO NÃO PERMITIDO.')
            return super().redirect_request(req, fp, code, msg, headers, newurl)

    nome, _ = artefato(chave)
    try:
        cliente = urllib.request.build_opener(urllib.request.ProxyHandler({}), GitHub())
        url = HCR_URL + nome.removeprefix('HCR-') if chave == '30' else RELEASE + nome
        with cliente.open(url, timeout=30) as resposta:
            dados = resposta.read(LIMITE + 1)
    except (OSError, HTTPException) as erro:
        raise Falha('FALHA AO BAIXAR O BINÁRIO DA PUBLICAÇÃO.') from erro
    mostrar(validar_binario(chave, dados))
    return dados


def garantir_websocket():
    programa = Path('/usr/bin/websockify')
    if not programa.exists():
        verificar_ubuntu()
        if not confirmar('INSTALAR WEBSOCKIFY PELO APT?'):
            raise Falha(CANCELADO)
        comando('/usr/bin/apt-get','update',interativo=True)
        comando('/usr/bin/apt-get','--no-remove','--no-upgrade','install','websockify',interativo=True)
    seguro(programa)


def porta(valor):
    if not re.fullmatch('[0-9]{1,5}', valor) or not 1 <= int(valor) <= 65535:
        raise Falha('PORTA INVÁLIDA.')
    return int(valor)


def dominio_dns(valor):
    valor = valor.lower().removesuffix('.')
    partes = valor.split('.')
    if (len(valor)>253 or len(partes)<2 or partes[-1].isdigit() or
            not all(re.fullmatch('[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?',p) for p in partes)):
        raise Falha('DOMÍNIO INVÁLIDO.')
    return valor


def modelo(chave, escuta, destino=None, dominio=''):

    nome, arquivo, _ = MODULOS[chave]
    local = porta(str(escuta))
    if local < 1024 or chave == '31':
        raise Falha('USE UMA PORTA LOCAL ENTRE 1024 E 65535 PARA UM SERVIÇO COMPATÍVEL.')
    identidade = 'DynamicUser=yes'
    dispositivos = 'PrivateDevices=yes'
    if chave == '33':
        identidade = 'User=ts-btun'
        dispositivos = 'DevicePolicy=closed\nDeviceAllow=/dev/net/tun rw'
        args = (f'--tcp-listen 127.0.0.1:{local} --udp-listen 127.0.0.1:{local} '
                '--tun tsbtun0 --auth pam --pam-service turboscript-btun --subnet 10.77.0.0/16 --stats-file=')
    elif chave == '32':
        args = f'--listen-addr 127.0.0.1:{local}'
    else:
        ssh = porta(str(destino))
        if ssh == local:
            raise Falha('AS PORTAS DEVEM SER DIFERENTES.')
        args = f'--listen 127.0.0.1:{local} --target 127.0.0.1:{ssh}'
        if chave == '30':
            args += ' --transport plain --max-download-frame 16384 --download-poll-timeout 6s'
        if chave in LOCAIS:
            args = f'127.0.0.1:{local} 127.0.0.1:{ssh}'
    tls = ''
    if chave == '34':
        tls = f'LoadCredential=key:{PASTA}/slowdns.key\n'
        args = (f'-udp 127.0.0.1:{local} -privkey-file ${{CREDENTIALS_DIRECTORY}}/key '
                f'{dominio_dns(dominio)} 127.0.0.1:{ssh}')
    if chave == '14':
        tls = f'LoadCredential=cert:{PASTA}/xhttp.crt\nLoadCredential=key:{PASTA}/xhttp.key\n'
        args += ' --tls-cert ${CREDENTIALS_DIRECTORY}/cert --tls-key ${CREDENTIALS_DIRECTORY}/key'
    limites = 'MemoryMax=256M\nTasksMax=128\nLimitNOFILE=1024\n' if chave in LOCAIS else ''
    return f"""[Unit]
Description=TurboScript {nome}
After=network.target

[Service]
Type=exec
{identidade}
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
{dispositivos}
ProtectKernelTunables=yes
ProtectKernelModules=yes
ProtectControlGroups=yes
CapabilityBoundingSet=
RestrictAddressFamilies=AF_INET AF_INET6 AF_UNIX
{limites}{tls}ExecStart={PASTA/arquivo} {args}

[Install]
WantedBy=multi-user.target
""".encode()


def seguro(path, pasta=False):
    for item in (path, *path.parents):
        s = item.lstat()
        tipo = stat.S_ISDIR if pasta or item != path else stat.S_ISREG
        if not tipo(s.st_mode) or s.st_uid or s.st_mode & 0o022:
            raise Falha('CAMINHO INSEGURO. OPERAÇÃO INTERROMPIDA.')


def preparar(chave):
    administrador()
    nome, arquivo, servico = MODULOS[chave]
    artefato(chave)
    if chave == '31':
        raise Falha('BTUN EXIGE REDE E AUTENTICAÇÃO JÁ CONFIGURADAS.')
    if chave == '33':
        requisitos_btun()
    local = porta(ler('PORTA LOCAL DE ESCUTA [1024–65535]'))
    alvo = None if chave in ('32','33') else porta(ler('PORTA SSH LOCAL [22]') or '22')
    dominio = dominio_dns(ler('DOMÍNIO DO SERVIÇO LOCAL')) if chave=='34' else ''
    config = modelo(chave, local, alvo, dominio)
    if not confirmar(f'INSTALAR {nome} EM 127.0.0.1:{local} SEM INICIAR?'):
        return CANCELADO
    seguro(UNIDADES, True)
    seguro(PASTA.parent, True)
    if not existe(PASTA):
        PASTA.mkdir(mode=0o755)
        PASTA.chmod(0o755)
    seguro(PASTA, True)
    if not PASTA.stat().st_mode & 0o001:
        raise Falha('O USUÁRIO DO SERVIÇO NÃO CONSEGUE ACESSAR O DIRETÓRIO DE BINÁRIOS.')
    binario, unidade_local = PASTA/arquivo, UNIDADES/servico
    if existe(binario) or existe(unidade_local) or unidade(chave).get('LoadState') != 'not-found':
        raise Falha('JÁ EXISTEM ARQUIVOS OU UMA UNIDADE. NADA SUBSTITUÍDO.')
    porta_livre(chave,local)
    if chave == '14':
        certificado_local(criar=True)
    dados = baixar(chave)
    if chave=='34':
        chave_dns(criar=True)
    criados = []
    try:
        for caminho, conteudo, modo in [(binario, dados, 0o755), (unidade_local, config, 0o644)]:
            with tempfile.NamedTemporaryFile(dir=caminho.parent) as tmp:
                tmp.write(conteudo)
                tmp.flush()
                os.fchmod(tmp.fileno(), modo)
                os.link(tmp.name, caminho)
                criados.append(caminho)
        comando('/usr/bin/systemctl', 'daemon-reload')
        conferir_servico(chave, unidade(chave))
    except BaseException:
        for caminho in reversed(criados):
            caminho.unlink(missing_ok=True)
        if unidade_local in criados:
            comando('/usr/bin/systemctl', 'daemon-reload')
        raise
    return 'INSTALADO. VOLTE À OPÇÃO DO SERVIÇO PARA INICIAR.'


def conferir_servico(chave, estado):
    _, arquivo, servico = MODULOS[chave]
    fragmento = UNIDADES/servico
    if (estado.get('LoadState') != 'loaded' or estado.get('FragmentPath') != str(fragmento)
            or estado.get('DropInPaths') or estado.get('NeedDaemonReload') != 'no'
            or estado.get('Id') != servico):
        raise Falha('UNIDADE ALTERADA OU NÃO RECONHECIDA. REVISE O SYSTEMD.')
    seguro(fragmento)
    caminho = PASTA/arquivo
    if chave == '31':
        caminho = Path('/usr/local/lib/btun/btun-server')
        if not Path('/dev/net/tun').is_char_device():
            raise Falha('DISPOSITIVO TUN AUSENTE.')
        for item in ('/etc/btun/server.env', '/etc/pam.d/btun'):
            seguro(Path(item))
        if hashlib.sha256(fragmento.read_bytes()).hexdigest() != '736abe0d53fddf6b71296cbbe524e75139820636081183a4bd1bdffd8681e65d':
            raise Falha('CONFIGURAÇÃO BTUN NÃO RECONHECIDA.')
    else:
        dados = fragmento.read_bytes()
        dominio = dominio_unidade(dados) if chave=='34' else ''
        portas = re.findall(rb'127\.0\.0\.1:([0-9]+)', dados)
        if len(portas) != (1 if chave == '32' else 2) or dados != modelo(chave, *(int(p) for p in portas), dominio=dominio):
            raise Falha('UNIDADE DIFERENTE DO MODELO DO GESTOR.')
        mostrar('ESCUTA LOCAL • 127.0.0.1:' + portas[0].decode())
    if not estado.get('ExecStart','').startswith('{ path=' + str(caminho) + ' ;'):
        raise Falha('EXECUTÁVEL DA UNIDADE NÃO RECONHECIDO.')
    seguro(caminho)
    if caminho.stat().st_size > LIMITE or not caminho.stat().st_mode & 0o111:
        raise Falha('EXECUTÁVEL INVÁLIDO.')
    conteudo = caminho.read_bytes()
    if (chave == '30' and os.uname().machine == 'x86_64' and
            hashlib.sha256(conteudo).hexdigest() == catalogo(MANIFESTO)['hcr-server-amd64']):
        mostrar('HCR LEGADO VERIFICADO • PARE E ATUALIZE EM 09 → 30 → 07.')
    else:
        mostrar(validar_binario(chave, conteudo))
    if chave != '31':
        return tuple(int(p) for p in portas)


def certificado_local(criar=False):
    import ssl
    crt, key = PASTA/'xhttp.crt', PASTA/'xhttp.key'
    if criar and not existe(crt) and not existe(key):
        with tempfile.TemporaryDirectory(dir=PASTA) as tmp:
            a, b = Path(tmp)/'cert', Path(tmp)/'key'
            comando('/usr/bin/openssl','req','-x509','-nodes','-newkey','rsa:2048',
                    '-days','365','-subj','/CN=localhost','-addext','subjectAltName=IP:127.0.0.1,DNS:localhost',
                    '-out',str(a),'-keyout',str(b))
            b.chmod(0o600)
            os.link(b,key)
            try:
                os.link(a,crt)
            except BaseException:
                key.unlink()
                raise
    if not crt.is_file() or not key.is_file() or key.stat().st_mode & 0o077:
        raise Falha('VERIFIQUE xhttp.crt E xhttp.key EM /usr/local/lib/turboscript.')
    seguro(crt)
    seguro(key)
    try:
        ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER).load_cert_chain(crt,key,password='')
    except OSError as erro:
        raise Falha('CERTIFICADO E CHAVE TLS INCOMPATÍVEIS.') from erro
    mostrar(comando('/usr/bin/openssl','x509','-noout','-checkend','0','-in',str(crt),'-fingerprint','-sha256'))


def escutando(pid, local, udp=False):
    if not re.fullmatch('[1-9][0-9]*',pid):
        return False
    saida = comando('/usr/bin/ss','-Hlunp' if udp else '-Hltnp','sport = :'+str(porta(str(local))))
    for linha in saida.splitlines():
        campos = linha.split()
        if len(campos) >= 6 and campos[3] == f'127.0.0.1:{local}' and f'pid={pid},' in linha:
            return True
    return False


def escuta_modulo(chave,pid,local):
    return ((chave=='34' or escutando(pid,local))
            and (chave not in ('33','34') or escutando(pid,local,udp=True)))


def verificar_escuta(chave):
    portas = conferir_servico(chave, unidade(chave))
    for tentativa in range(12):
        dados = unidade(chave)
        pid = dados.get('MainPID','')
        if (dados.get('ActiveState') == 'active' and escuta_modulo(chave,pid,portas[0])):
            return f'{MODULOS[chave][0]} • ATIVO EM 127.0.0.1:{portas[0]}'
        if dados.get('ActiveState') in ('failed','inactive'):
            break
        time.sleep(0.25)
    raise Falha('ESCUTA NÃO CONFIRMADA. CONSULTE journalctl -u '+MODULOS[chave][2])


def modificar(chave, acao):
    administrador()
    if chave == '31' or acao not in ('editar','remover'):
        raise Falha('OPERAÇÃO INDISPONÍVEL.')
    nome, arquivo, servico = MODULOS[chave]
    caminho, binario = UNIDADES/servico, PASTA/arquivo
    portas = conferir_servico(chave, unidade(chave))
    antigo = caminho.read_bytes()
    if acao == 'editar':
        local = porta(ler(f'PORTA LOCAL [{portas[0]}]') or str(portas[0]))
        ssh = None if chave in ('32','33') else porta(ler(f'PORTA SSH [{portas[1]}]') or str(portas[1]))
        dominio = ''
        if chave == '34':
            anterior = dominio_unidade(antigo)
            dominio = ler(f'DOMÍNIO [{anterior}]') or anterior
        novo = modelo(chave, local, ssh, dominio)
        if novo == antigo:
            return 'CONFIGURAÇÃO INALTERADA.'
        if local != portas[0]:
            porta_livre(chave,local)
        pergunta = f'APLICAR A NOVA CONFIGURAÇÃO DE {nome}?'
    else:
        pergunta = f'REMOVER A UNIDADE E O BINÁRIO DE {nome}?'
    if not confirmar(pergunta):
        return CANCELADO
    estado = unidade(chave)
    conferir_servico(chave, estado)
    if estado.get('ActiveState') != 'inactive':
        raise Falha('PARE O SERVIÇO ANTES DE ALTERAR OU REMOVER.')
    if acao == 'remover' and estado.get('UnitFileState') != 'disabled':
        raise Falha('DESATIVE O INÍCIO AUTOMÁTICO NA OPÇÃO 08.')
    if caminho.read_bytes() != antigo:
        raise Falha('CONFIGURAÇÃO ALTERADA. TENTE NOVAMENTE.')
    with tempfile.TemporaryDirectory(dir=UNIDADES) as tmp:
        backup = Path(tmp)/'anterior'
        os.link(caminho, backup)
        try:
            if acao == 'editar':
                f = Path(tmp)/'unidade'
                f.write_bytes(novo)
                f.chmod(0o644)
                os.replace(f,caminho)
            else:
                caminho.unlink()
            comando('/usr/bin/systemctl','daemon-reload')
            atualizado = unidade(chave)
            if acao == 'editar':
                conferir_servico(chave, atualizado)
                return 'CONFIGURAÇÕES ATUALIZADAS. SERVIÇO PARADO.'
            if atualizado.get('LoadState') != 'not-found':
                raise Falha('REMOÇÃO NÃO CONFIRMADA.')
            binario.unlink()
        except BaseException:
            os.replace(backup,caminho)
            comando('/usr/bin/systemctl','daemon-reload')
            raise
    return 'SERVIÇO REMOVIDO.' + (' CERTIFICADO E CHAVE PRESERVADOS.' if chave=='14' else ' CHAVES PRESERVADAS.' if chave=='34' else '')


def porta_livre(chave, local):
    for argumento in {'33':['-Hltn','-Hlun'],'34':['-Hlun']}.get(chave,['-Hltn']):
        if comando('/usr/bin/ss', argumento, 'sport = :'+str(porta(str(local)))):
            raise Falha('PORTA JÁ OCUPADA.')


def base_btun():
    if not Path('/dev/net/tun').is_char_device():
        raise Falha('DISPOSITIVO TUN AUSENTE. CONSULTE O PROVEDOR DA VPS.')
    perfil = Path('/etc/pam.d/turboscript-btun')
    if not perfil.is_file() or not perfil.stat().st_size:
        raise Falha('FALTA O PERFIL PAM DEDICADO /etc/pam.d/turboscript-btun.')
    seguro(perfil)


def requisitos_btun():
    import json
    base_btun()
    try:
        conta = pwd.getpwnam('ts-btun')
    except KeyError:
        raise Falha('FALTA A CONTA DE SERVIÇO ts-btun.') from None
    dono = Path('/sys/class/net/tsbtun0/owner')
    if (not conta.pw_uid or not conta.pw_gid or conta.pw_shell not in ('/usr/sbin/nologin','/sbin/nologin','/bin/false')
            or not dono.is_file()
            or dono.read_text().strip() != str(conta.pw_uid)):
        raise Falha('A INTERFACE TUN PERSISTENTE tsbtun0 DEVE PERTENCER A ts-btun.')
    info = json.loads(comando('/usr/sbin/ip','-j','-4','addr','show','dev','tsbtun0'))
    if not info or 'UP' not in info[0]['flags'] or not any(
            a.get('local')=='10.77.0.1' and a.get('prefixlen')==16 for a in info[0]['addr_info']):
        raise Falha('A INTERFACE tsbtun0 DEVE ESTAR ATIVA COM 10.77.0.1/16.')


def dominio_unidade(dados):
    trecho = re.search(rb'/key ([a-z0-9.-]+) 127\.0\.0\.1:',dados)
    if not trecho:
        raise Falha('DOMÍNIO DA UNIDADE INVÁLIDO.')
    return dominio_dns(trecho[1].decode('ascii'))


def chave_dns(criar=False):
    """A chave privada X25519 nunca é passada em argumento nem escrita no log."""
    path = PASTA/'slowdns.key'
    if criar and not existe(path):
        with tempfile.NamedTemporaryFile(dir=PASTA) as tmp:
            tmp.write(os.urandom(32).hex().encode()+b'\n')
            tmp.flush()
            os.fchmod(tmp.fileno(),0o600)
            os.link(tmp.name,path)
    seguro(path)
    if path.stat().st_mode & 0o077 or path.stat().st_size not in (64,65):
        raise Falha('CHAVE LOCAL INSEGURA OU INVÁLIDA.')
    privada = path.read_bytes().strip()
    if not re.fullmatch(b'[a-f0-9]{64}',privada):
        raise Falha('FORMATO DA CHAVE INVÁLIDO.')
    # X25519 em PKCS#8 (RFC 8410). O OpenSSL recebe a chave somente pela entrada padrão.
    der = bytes.fromhex('302e020100300506032b656e04220420'+privada.decode('ascii'))
    resultado = subprocess.run(['/usr/bin/openssl','pkey','-inform','DER','-pubout','-outform','DER'],
                               input=der,capture_output=True,env=AMBIENTE,cwd='/')
    if (resultado.returncode or len(resultado.stdout)!=44 or
            not resultado.stdout.startswith(bytes.fromhex('302a300506032b656e032100'))):
        raise Falha('NÃO FOI POSSÍVEL VALIDAR A CHAVE X25519.')
    return resultado.stdout[-32:].hex()


def verificar_rotas(rotas):
    import ipaddress
    rede=ipaddress.ip_network('10.77.0.0/16')
    for rota in rotas:
        dst=rota.get('dst','default')
        if dst not in ('default','0.0.0.0/0') and rede.overlaps(ipaddress.ip_network(dst,strict=False)):
            raise Falha('A REDE 10.77.0.0/16 JÁ ESTÁ EM USO. NENHUMA INTERFACE CRIADA.')


def preparar_tun():
    import json
    administrador()
    base_btun()
    interface=Path('/sys/class/net/tsbtun0')
    if interface.exists():
        requisitos_btun()
        return 'INTERFACE TUN JÁ PREPARADA.'
    verificar_rotas(json.loads(comando('/usr/sbin/ip','-j','-4','route','show','table','all')))
    try:
        usuario=pwd.getpwnam('ts-btun')
    except KeyError:
        usuario=None
    if usuario is None:
        mostrar('SERÁ CRIADA A CONTA DE SISTEMA ts-btun SEM SHELL. A CONTA SERÁ MANTIDA.')
    elif (not usuario.pw_uid or not usuario.pw_gid or
          usuario.pw_shell not in ('/usr/sbin/nologin','/sbin/nologin','/bin/false')):
        raise Falha('CONTA DE SERVIÇO EXISTENTE INCOMPATÍVEL.')
    if not confirmar('CRIAR tsbtun0 EM 10.77.0.1/16 ATÉ REINICIAR A VPS?'):
        return CANCELADO
    if usuario is None:
        comando('/usr/sbin/useradd','--system','--no-create-home','--user-group','--home-dir',
                '/nonexistent','--shell','/usr/sbin/nologin','ts-btun')
        usuario=pwd.getpwnam('ts-btun')
    uid=str(usuario.pw_uid)
    comando('/usr/sbin/ip','tuntap','add','dev','tsbtun0','mode','tun','user',uid)
    try:
        comando('/usr/sbin/ip','addr','add','10.77.0.1/16','dev','tsbtun0')
        comando('/usr/sbin/ip','link','set','dev','tsbtun0','up')
        requisitos_btun()
    except BaseException:
        if (interface/'owner').read_text().strip()==uid:
            comando('/usr/sbin/ip','tuntap','del','dev','tsbtun0','mode','tun')
        raise
    return 'TUN LOCAL PREPARADA. USE 09 → 33 PARA CONFIGURAR O BTUN.'


VERSAO = '1.0.0-rc6'
BIN = Path('/usr/local/bin')
ALVO = BIN/'turboscript'
ATALHO = BIN/'menu'
ANTERIOR = BIN/'.turboscript.anterior'
MARCA = b'#!/usr/bin/python3 -IB\n# TurboScript | gestor local v1\n'
AMBIENTE = {'PATH':'/usr/sbin:/usr/bin:/sbin:/bin', 'LC_ALL':'C.UTF-8', 'HOME':'/root',
            'TERM':'xterm', 'SYSTEMD_PAGER':'cat'}
CANCELADO = 'OPERAÇÃO CANCELADA.'


class Falha(Exception):
    pass


def administrador():
    if os.geteuid() != 0:
        raise Falha('ESTA OPERAÇÃO EXIGE UMA CONTA ADMINISTRATIVA.')


def confirmar(texto):
    return ler(texto + ' [s/N]').lower() == 's'


def comando(*args, interativo=False):
    p = subprocess.run(args, env=AMBIENTE, cwd='/', text=True, errors='replace',
                       stdin=None if interativo else subprocess.DEVNULL,
                       capture_output=not interativo)
    if p.returncode:
        raise Falha(f'FALHA EM {Path(args[0]).name.upper()} • CÓDIGO {p.returncode}.')
    return (p.stdout or '').strip()


def existe(path):
    return os.path.lexists(path)


def conferir(path):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_uid or info.st_mode & 0o022:
        raise Falha('ARQUIVO ALHEIO OU INSEGURO. OPERAÇÃO INTERROMPIDA.')
    dados = path.read_bytes()
    if not dados.startswith(MARCA):
        raise Falha('O ARQUIVO EXISTENTE PERTENCE A OUTRO PROGRAMA.')
    return dados


def gravar(path, dados):
    if existe(path):
        conferir(path)
    with tempfile.NamedTemporaryFile(dir=BIN, delete=False) as arq:
        nome = Path(arq.name)
        try:
            arq.write(dados)
            arq.flush()
            os.fchmod(arq.fileno(), 0o755)
            os.fsync(arq.fileno())
            os.replace(nome, path)
        finally:
            nome.unlink(missing_ok=True)


def atalho_nosso():
    return ATALHO.is_symlink() and os.readlink(ATALHO) == str(ALVO)


def instalar(operacao):
    administrador()
    for pasta in (BIN.parent, BIN):
        s = pasta.lstat()
        if not stat.S_ISDIR(s.st_mode) or s.st_uid or s.st_mode & 0o022:
            raise Falha('DIRETÓRIO DE INSTALAÇÃO INSEGURO.')
    if operacao == 'remover':
        conferir(ALVO)
        if existe(ANTERIOR):
            conferir(ANTERIOR)
        if atalho_nosso():
            ATALHO.unlink()
        ANTERIOR.unlink(missing_ok=True)
        ALVO.unlink()
        return 'GESTOR REMOVIDO. CONTAS, CONFIGURAÇÕES E SERVIÇOS PRESERVADOS.'
    if operacao == 'restaurar':
        conferir(ALVO)
        gravar(ALVO, conferir(ANTERIOR))
        return 'VERSÃO ANTERIOR RESTAURADA. ABRA O GESTOR NOVAMENTE.'
    novo = Path(__file__).read_bytes()
    if not novo.startswith(MARCA):
        raise Falha('FORMATO DE INSTALAÇÃO INVÁLIDO.')
    if existe(ALVO):
        atual = conferir(ALVO)
        if atual != novo:
            gravar(ANTERIOR, atual)
    gravar(ALVO, novo)
    if not existe(ATALHO) and not shutil.which('menu', path=AMBIENTE['PATH']):
        ATALHO.symlink_to(ALVO)
    return ('INSTALAÇÃO CONCLUÍDA • USE turboscript OU menu' if atalho_nosso()
            else 'INSTALAÇÃO CONCLUÍDA • USE turboscript • COMANDO menu PRESERVADO')


def hoje():
    return datetime.now(timezone.utc).date()


def nome_valido(nome):
    if not re.fullmatch(r'ts_[a-z][a-z0-9_-]{0,23}', nome):
        raise Falha('USE O PREFIXO ts_ E UM NOME EM MINÚSCULAS. EXEMPLO: ts_joao')


def localizar(nome):
    nome_valido(nome)
    try:
        u = pwd.getpwnam(nome)
        g = grp.getgrgid(u.pw_gid)
    except KeyError:
        raise Falha('CONTA GERENCIADA NÃO ENCONTRADA.') from None
    marca = re.fullmatch(r'TurboScript-v1 (\d{4}-\d\d-\d\d) (ativa|bloqueada)', u.pw_gecos)
    if (not marca or u.pw_uid < 1000 or u.pw_gid < 1000 or u.pw_name != nome
            or g.gr_name != nome or u.pw_dir != '/nonexistent'
            or u.pw_shell != '/usr/sbin/nologin'
            or set(os.getgrouplist(nome, u.pw_gid)) != {u.pw_gid}):
        raise Falha('CONTA EXTERNA OU COM PERMISSÕES ALTERADAS. AÇÃO RECUSADA.')
    return date.fromisoformat(marca[1]), marca[2]


def contas():
    for u in sorted(pwd.getpwall(), key=lambda item: item.pw_name):
        if u.pw_name.startswith('ts_'):
            try:
                vence, modo = localizar(u.pw_name)
            except (Falha, ValueError):
                continue
            yield u.pw_name, vence, modo


def estado(nome):
    vence, modo = localizar(nome)
    if modo == 'ativa' and vence <= hoje():
        modo = 'vencida'
    return f'{nome} • {modo.upper()} • VALIDADE {vence:%d/%m/%Y} UTC'


def validade(dias):
    if not 1 <= dias <= 3650:
        raise Falha('A VALIDADE DEVE SER DE 1 A 3650 DIAS.')
    return hoje() + timedelta(days=dias)


def criar(nome, dias):
    administrador()
    nome_valido(nome)
    fim = validade(dias)
    for consulta in (pwd.getpwnam, grp.getgrnam):
        try:
            consulta(nome)
        except KeyError:
            continue
        raise Falha('NOME JÁ UTILIZADO.')
    comando('/usr/sbin/useradd', '-U', '-M', '-l',
            '-d', '/nonexistent', '-s', '/usr/sbin/nologin',
            '-e', '1970-01-02', '-c', f'TurboScript-v1 {fim} bloqueada', nome)
    return estado(nome)


def alterar(nome, acao, dias=0):
    administrador()
    fim, modo = localizar(nome)
    if acao == 'remover':
        comando('/usr/sbin/userdel', nome)
        return 'CONTA REMOVIDA. ARQUIVOS PESSOAIS NÃO FORAM APAGADOS.'
    if acao == 'senha':
        if not sys.stdin.isatty():
            raise Falha('USE UM TERMINAL INTERATIVO PARA ALTERAR A SENHA.')
        comando('/usr/bin/passwd', nome, interativo=True)
        return estado(nome)
    if acao == 'bloquear':
        modo = 'bloqueada'
    elif acao == 'liberar':
        if fim <= hoje():
            raise Falha('RENOVE A VALIDADE ANTES DE DESBLOQUEAR.')
        situacao = comando('/usr/bin/passwd', '-S', nome).split()
        if len(situacao) < 2 or situacao[1] != 'P':
            raise Falha('DEFINA UMA SENHA VÁLIDA ANTES DE DESBLOQUEAR.')
        modo = 'ativa'
    elif acao == 'renovar':
        fim = validade(dias)
    elif acao == 'somar':
        validade(dias)
        fim = max(fim, hoje()) + timedelta(days=dias)
    else:
        raise Falha(INVALIDA)
    expira = '1970-01-02' if modo == 'bloqueada' else str(fim)
    comando('/usr/sbin/usermod', '-e', expira, '-c', f'TurboScript-v1 {fim} {modo}', nome)
    return estado(nome)


def usuarios(op):
    if op == '4':
        return '\n'.join(estado(n) for n, _, _ in contas()) or 'NENHUMA CONTA DO TURBOSCRIPT.'
    if op == '5':
        return sessoes()
    administrador()
    nome = ler('USUÁRIO COM PREFIXO ts_')
    if not nome:
        return CANCELADO
    if op == '1':
        mostrar('CONTA LINUX SEM SHELL INTERATIVO. O ACESSO SSH DEPENDE DA POLÍTICA DA VPS.', 33)
        dias = int(ler('DIAS DE VALIDADE [30]') or '30')
        if not confirmar('CRIAR CONTA REAL?'):
            return CANCELADO
        mostrar(criar(nome, dias))
        mostrar('SE A SENHA FOR CANCELADA, A CONTA CONTINUARÁ BLOQUEADA.', 33)
        alterar(nome, 'senha')
        return alterar(nome, 'liberar')
    mostrar(estado(nome))
    if op in ('6','9'):
        dias = int(ler('DIAS [30]') or '30')
        return alterar(nome, 'renovar' if op == '6' else 'somar', dias)
    acao = {'2':'remover','3':'senha','7':'liberar','8':'bloquear'}[op]
    if acao != 'senha' and not confirmar(acao.upper() + ' ESTA CONTA?'):
        return CANCELADO
    return alterar(nome, acao)


# Somente unidades conhecidas. SSH é consultado, nunca parado ou reconfigurado.
SERVICOS = {
    '1': ('OPENSSH • CONSULTA', 'ssh.service', None),
    '2': ('DROPBEAR • CONSULTA', 'dropbear.service', None),
    '3': ('OPENVPN', 'openvpn.service', 'openvpn'),
    '4': ('SSL/TLS', 'stunnel4.service', 'stunnel4'),
    '6': ('SQUID', 'squid.service', 'squid'),
    '8': ('V2RAY', 'v2ray.service', 'v2ray'),
    '9': ('XRAY • SERVIÇO EXISTENTE', 'xray.service', None),
    '10': ('SHADOWSOCKS', 'shadowsocks-libev.service', 'shadowsocks-libev'),
    '15': ('SLOWDNS • SERVIÇO EXISTENTE', 'slowdns.service', None),
    '16': ('MULTIPLEXADOR SSLH', 'sslh.service', 'sslh'),
    '18': ('SOCKS5 • DANTE', 'danted.service', 'dante-server'),
    '24': ('FAIL2BAN', 'fail2ban.service', 'fail2ban'),
    '29': ('NGINX', 'nginx.service', 'nginx'),
}
SERVICOS.update({k:(nome, servico, None) for k,(nome, _, servico) in MODULOS.items()})
SERVICOS = dict(sorted(SERVICOS.items(), key=lambda par: int(par[0])))
ESTADOS = dict(active='ATIVO', inactive='PARADO', failed='FALHA', activating='INICIANDO',
               deactivating='PARANDO', enabled='ATIVADO', disabled='DESATIVADO',
               static='ESTÁTICO', masked='BLOQUEADO', loaded='CARREGADO', **{'not-found':'AUSENTE'})


def unidade(chave):
    _, servico, _ = SERVICOS[chave]
    dados = comando('/usr/bin/systemctl', 'show', '--no-pager', '-p', 'LoadState',
                    '-p', 'ActiveState', '-p', 'UnitFileState', '-p', 'ExecStart',
                    '-p', 'Id', '-p', 'MainPID', '-p', 'FragmentPath', '-p', 'DropInPaths', '-p', 'NeedDaemonReload', servico)
    return dict(l.split('=', 1) for l in dados.splitlines() if '=' in l)


def verificar_ubuntu():
    if not Path('/etc/os-release').is_file():
        raise Falha('DISTRIBUIÇÃO NÃO IDENTIFICADA.')
    so = dict(l.split('=',1) for l in Path('/etc/os-release').read_text().splitlines() if '=' in l)
    if so.get('ID','').strip('"') != 'ubuntu' or so.get('VERSION_ID','').strip('"') != '22.04':
        raise Falha('INSTALAÇÃO DE PACOTES LIMITADA AO UBUNTU 22.04.')


# Somente caminhos e programas fixos. A consulta não imprime conteúdo dos arquivos.
CONFIG_APT = {
    '3': ('/etc/openvpn/server/*.conf', '/etc/openvpn/*.conf'),
    '4': ('/etc/stunnel/*.conf',),
    '6': ('/etc/squid/squid.conf',),
    '8': ('/etc/v2ray/config.json',),
    '10': ('/etc/shadowsocks-libev/config.json',),
    '16': ('/etc/default/sslh','/etc/sslh.cfg'),
    '18': ('/etc/danted.conf',),
    '24': ('/etc/fail2ban/jail.conf','/etc/fail2ban/jail.local','/etc/fail2ban/jail.d/*.conf'),
    '29': ('/etc/nginx/nginx.conf','/etc/nginx/sites-enabled/*'),
}
VALIDADORES = {
    '6': ('/usr/sbin/squid','-k','parse'),
    '18': ('/usr/sbin/danted','-V'),
    '24': ('/usr/bin/fail2ban-client','-t'),
    '29': ('/usr/sbin/nginx','-t'),
}


def revisar_pacote(chave):
    import glob
    import json
    administrador()
    _, _, pacote = SERVICOS[chave]
    padroes = CONFIG_APT[chave]
    instalacao = comando('/usr/bin/dpkg-query','-W','-f=${Status} ${Version}',pacote)
    if not instalacao.startswith('install ok installed '):
        raise Falha('PACOTE NÃO CONFIGURADO.')
    saida = [pacote+' • '+instalacao.split()[-1]]
    arquivos = [Path(arq) for padrao in padroes for arq in sorted(glob.glob(padrao)) if Path(arq).is_file()]
    if not arquivos:
        return '\n'.join(saida+['SEM CONFIGURAÇÃO NOS CAMINHOS PADRÃO', *padroes])
    for arquivo in arquivos:
        info = arquivo.stat()
        if info.st_uid or info.st_mode & 0o022:
            raise Falha('ARQUIVO SEM PROTEÇÃO DE ESCRITA. CONFIRA AS PERMISSÕES.')
        if not info.st_size:
            raise Falha('CONFIGURAÇÃO VAZIA.')
        saida.append(''.join(x for x in str(arquivo) if x.isprintable()))
    if chave in VALIDADORES:
        try:
            comando(*VALIDADORES[chave])
        except Falha as erro:
            raise Falha('O VALIDADOR DO PACOTE NÃO CONFIRMOU A SINTAXE.') from erro
        saida.append('VALIDADOR DO PACOTE • OK')
    elif chave in ('8','10'):
        try:
            if not isinstance(json.loads(arquivos[0].read_bytes()),dict):
                raise ValueError()
        except ValueError:
            raise Falha('ARQUIVO FORA DO FORMATO JSON ESTRITO.') from None
        saida.append('JSON VÁLIDO • SEM VALIDAÇÃO DO PROTOCOLO')
    else:
        saida.append('PRESENÇA E PERMISSÕES CONFERIDAS • SINTAXE NÃO VERIFICADA')
    return '\n'.join(saida)


def reconfigurar_pacote(chave):
    administrador()
    verificar_ubuntu()
    if chave not in CONFIG_APT:
        raise Falha('PACOTE NÃO GERENCIADO.')
    nome, servico, pacote = SERVICOS[chave]
    mostrar('O ASSISTENTE DO UBUNTU PODE ALTERAR ARQUIVOS, REINICIAR SERVIÇOS OU INTERROMPER CONEXÕES.',33)
    if not confirmar('EXECUTAR A RECONFIGURAÇÃO DO PACOTE '+nome+'?'):
        return CANCELADO
    comando('/usr/sbin/dpkg-reconfigure','-f','readline',pacote,interativo=True)
    estado=unidade(chave)
    if estado.get('LoadState')!='loaded' or estado.get('ActiveState')=='failed':
        raise Falha('RECONFIGURAÇÃO ENCERRADA. VERIFIQUE A UNIDADE '+servico)
    return revisar_pacote(chave)


def gerenciar(chave, inicio=False):
    if chave=='35' and not inicio:
        return preparar_tun()
    nome, servico, pacote = SERVICOS[chave]
    abrir(nome)
    dados = unidade(chave)
    for rotulo, campo in [('UNIDADE', 'LoadState'), ('ESTADO', 'ActiveState'), ('INÍCIO', 'UnitFileState')]:
        mostrar(rotulo + ' • ' + ESTADOS.get(dados.get(campo), 'INDEFINIDO'))
    if chave in MODULOS:
        mostrar(servico)
        if dados.get('LoadState') == 'not-found':
            if chave == '31':
                return 'BTUN EXIGE INSTALAÇÃO PRÉVIA COM TUN, PAM E ROTEAMENTO. NENHUMA ALTERAÇÃO.'
            if inicio:
                return 'INSTALE PRIMEIRO NA OPÇÃO 09.'
            return preparar(chave)
        if dados.get('LoadState') == 'loaded':
            conferir_servico(chave, dados)
    elif chave in ('9','15'):
        if dados.get('LoadState') != 'loaded':
            return nome + ' • SOMENTE UNIDADES EXISTENTES.'
    elif not pacote:
        return nome + ' • SOMENTE CONSULTA PARA PRESERVAR O ACESSO À VPS.'
    if dados.get('LoadState') == 'not-found':
        if inicio:
            return 'SERVIÇO AUSENTE.'
        verificar_ubuntu()
        administrador()
        mostrar('O APT PODE ATIVAR O SERVIÇO E ABRIR PORTAS. REVISE A CONFIGURAÇÃO.', 33)
        if not confirmar('INSTALAR ' + nome + ' PELO APT DA VPS?'):
            return CANCELADO
        comando('/usr/bin/apt-get', 'update', interativo=True)
        comando('/usr/bin/apt-get', '--no-upgrade', '--no-remove', 'install', pacote, interativo=True)
        if unidade(chave).get('LoadState') != 'loaded':
            raise Falha('CONFIRA O PACOTE E A UNIDADE DO SERVIÇO.')
        return 'PACOTE INSTALADO. VOLTE AO SERVIÇO E USE 04 PARA CONFERIR A CONFIGURAÇÃO.'
    if dados.get('LoadState') != 'loaded':
        return 'UNIDADE INDISPONÍVEL.'
    acoes = {'1':('enable','ATIVAR NO INÍCIO'), '2':('disable','DESATIVAR NO INÍCIO')} if inicio else {
             '1':('start','INICIAR'), '2':('stop','PARAR'), '3':('restart','REINICIAR')}
    proprio = chave in MODULOS and chave != '31'
    if pacote and not inicio:
        acoes.update({'4':('revisar','CONFERIR CONFIGURAÇÃO'), '5':('reconfigurar','RECONFIGURAR PELO UBUNTU')})
    if proprio and not inicio:
        acoes.update({'4':('editar','ALTERAR PORTAS'), '5':('remover','REMOVER SERVIÇO'),
                      '6':('verificar','VERIFICAR ESCUTA E PROCESSO')})
    if chave=='30' and not inicio:
        acoes['7']=('hcr','ATUALIZAR HCR')
    if chave=='34' and not inicio:
        acoes['4']=('editar','ALTERAR PORTAS OU DOMÍNIO')
        acoes['7']=('publica','CONSULTAR CHAVE PÚBLICA')
    for n, (_, rotulo) in acoes.items():
        mostrar(f'[{n}] {rotulo}')
    mostrar('[0] VOLTAR')
    op = ler('OPÇÃO')
    if re.fullmatch('0[0-9]',op):
        op = op[1]
    if op in ('0', '00', ''):
        return CANCELADO
    if op not in acoes:
        return INVALIDA
    administrador()
    acao, nome_acao = acoes[op]
    if acao=='revisar':
        return revisar_pacote(chave)
    if acao=='reconfigurar':
        return reconfigurar_pacote(chave)
    if acao in ('editar','remover'):
        return modificar(chave, acao)
    if acao=='hcr':
        return atualizar_hcr()
    if acao=='publica':
        return 'CHAVE PÚBLICA • '+chave_dns()
    if acao == 'verificar':
        return verificar_escuta(chave)
    if chave=='33' and acao=='enable':
        mostrar('A INTERFACE DA OPÇÃO 35 NÃO SOBREVIVE AO REINÍCIO. ATIVE SÓ SE A VPS RECRIAR tsbtun0.',33)
    if not confirmar(nome_acao + ' ' + nome + '? CONEXÕES PODEM SER INTERROMPIDAS.'):
        return CANCELADO
    if chave in MODULOS:
        conferir_servico(chave, unidade(chave))
    if chave == '34' and acao in ('start','restart','enable'):
        chave_dns()
    if chave == '17' and acao in ('start','restart','enable'):
        garantir_websocket()
    if chave == '33' and acao in ('start','restart','enable'):
        requisitos_btun()
    if chave == '14' and acao in ('start','restart','enable'):
        certificado_local()
    comando('/usr/bin/systemctl', acao, servico)
    if proprio and acao in ('start', 'restart'):
        return verificar_escuta(chave)
    novo = unidade(chave)
    concluido = {'enable':'enabled','disable':'disabled','start':'active','restart':'active','stop':'inactive'}[acao]
    if novo.get('UnitFileState' if inicio else 'ActiveState') != concluido:
        return 'ESTADO ESPERADO NÃO CONFIRMADO. CONSULTE O SERVIÇO.'
    return nome + ' • ' + ESTADOS[concluido]


def diagnostico_servicos():
    """Consulta local sem executar binários dos protocolos ou registrar dados de contas."""
    from contextlib import redirect_stdout
    from io import StringIO
    resultado = [f'TURBOSCRIPT {VERSAO} • {os.uname().machine}']
    for programa in ('systemctl','ss','openssl','ip'):
        resultado.append(programa.upper()+' • '+('PRESENTE' if shutil.which(programa,path=AMBIENTE['PATH']) else 'AUSENTE'))
    if not Path('/run/systemd/system').is_dir():
        resultado.append('SYSTEMD INDISPONÍVEL • CONSULTA DOS SERVIÇOS IGNORADA')
    else:
        for chave, (nome, servico, _) in SERVICOS.items():
            try:
                dados = unidade(chave)
                if dados.get('LoadState') != 'loaded':
                    resumo = ESTADOS.get(dados.get('LoadState'),'INDISPONÍVEL')
                else:
                    resumo = ESTADOS.get(dados.get('ActiveState'),'INDEFINIDO')
                    if chave in MODULOS:
                        if os.geteuid():
                            resumo += ' • INTEGRIDADE EXIGE ROOT'
                        else:
                            with redirect_stdout(StringIO()):
                                portas = conferir_servico(chave,dados)
                            resumo += ' • SHA-256 OK'
                            if portas and dados.get('ActiveState')=='active':
                                pid = dados.get('MainPID','')
                                ok = escuta_modulo(chave,pid,portas[0])
                                resumo += ' • ESCUTA OK' if ok else ' • ESCUTA NÃO CONFIRMADA'
            except (Falha,OSError,ValueError):
                resumo = 'FALHA NA CONSULTA OU INTEGRIDADE'
            resultado.append(f'{int(chave):02} {nome} • {resumo}')
    try:
        requisitos_btun()
        resultado.append('BTUN LOCAL • PRÉ-REQUISITOS PRESENTES')
    except Falha as erro:
        resultado.append('BTUN LOCAL • '+str(erro))
    except (OSError,ValueError,KeyError):
        resultado.append('BTUN LOCAL • PRÉ-REQUISITOS NÃO CONFIRMADOS')
    return '\n'.join(resultado)


def diagnostico(op):
    if op == '7':
        return diagnostico_servicos()
    if op == '1':
        uso = shutil.disk_usage('/')
        v = valores()
        return (f"CPU LÓGICAS • {os.cpu_count() or '?'}\nRAM EM USO • {v['mem_used_percent']}\n"
                f"DISCO / • {uso.free/2**30:.1f} GiB LIVRES DE {uso.total/2**30:.1f} GiB")
    if op == '2':
        swap = dict(re.findall(r'^(SwapTotal|SwapFree):\s+(\d+)', (PROC/'meminfo').read_text(), re.M))
        return f"SWAP • {int(swap['SwapFree'])/1024:.0f} MiB LIVRES DE {int(swap['SwapTotal'])/1024:.0f} MiB"
    if op == '3':
        return 'TCP • ' + (PROC/'sys/net/ipv4/tcp_congestion_control').read_text().strip().upper()
    if op == '4':
        interfaces = [l.split(':',1)[1].split() for l in (PROC/'net/dev').read_text().splitlines()
                      if ':' in l and l.split(':')[0].strip() != 'lo']
        rx, tx = (sum(int(l[i]) for l in interfaces)/2**20 for i in [0,8])
        return f'TOTAIS DAS INTERFACES SEM LOOPBACK\nRECEBIDO {rx:.1f} MiB • ENVIADO {tx:.1f} MiB'
    if op == '5':
        return time.strftime('HORA LOCAL • %d/%m/%Y %H:%M %Z %z')
    if op == '6':
        total = int(float((PROC/'uptime').read_text().split()[0]))
        return f'TEMPO LIGADO • {total//86400} DIAS, {total//3600%24} HORAS E {total//60%60} MINUTOS'
    raise Falha(INVALIDA)


def arquivos(op):
    if op == '1':
        return 'TURBOSCRIPT ' + VERSAO + '\nSHA-256 LOCAL\n' + hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    if op == '2':
        arch = {'x86_64':'amd64','aarch64':'arm64'}.get(os.uname().machine)
        if arch is None:
            raise Falha('ARQUITETURA AUSENTE NO MANIFESTO.')
        return '\n'.join(n for n in catalogo(MANIFESTO) if n.endswith('-'+arch))
    if op == '3':
        return verificar(Path.cwd()/'binarios-v1')
    if op == '4':
        return 'EXECUTE O INSTALADOR DA NOVA VERSÃO COM SHA-256 CONFERIDO. A VERSÃO ATUAL SERÁ PRESERVADA.'
    if op == '5' and confirmar('RESTAURAR O GESTOR ANTERIOR?'):
        return instalar('restaurar')
    return CANCELADO


GRUPOS = {
    '1': ('CONTAS LINUX • ACESSO SSH SEM SHELL', {
        '1':'CRIAR CONTA', '2':'REMOVER CONTA', '3':'ALTERAR SENHA', '4':'LISTAR CONTAS',
        '5':'SESSÕES SSH', '6':'RENOVAR A PARTIR DE HOJE', '7':'DESBLOQUEAR',
        '8':'BLOQUEAR', '9':'ACRESCENTAR DIAS'}, usuarios),
    '2': ('FERRAMENTAS', {'1':'CPU, RAM E DISCO', '2':'SWAP','3':'CONTROLE TCP',
                         '4':'TRÁFEGO ACUMULADO', '5':'DATA E FUSO HORÁRIO','6':'TEMPO LIGADO'}, diagnostico),
    '7': ('DIAGNÓSTICOS', {'1':'RECURSOS DA VPS','3':'ALGORITMO TCP','4':'TRÁFEGO','6':'TEMPO LIGADO','7':'VERIFICAR SERVIÇOS E DEPENDÊNCIAS'}, diagnostico),
    '8': ('INÍCIO DOS SERVIÇOS', {k:v[0] for k,v in SERVICOS.items() if k not in ('1','2')}, lambda n: gerenciar(n,True)),
    '9': ('SERVIÇOS E PROTOCOLOS', {k:v[0] for k,v in SERVICOS.items()} | {'35':'PREPARAR TUN LOCAL DO BTUN'}, gerenciar),
    '10': ('ATUALIZAÇÃO E INTEGRIDADE', {'1':'VERSÃO E SHA-256 LOCAL','2':'CATÁLOGO POR ARQUITETURA',
            '3':'CONFERIR ARQUIVOS EM binarios-v1','4':'COMO ATUALIZAR','5':'RESTAURAR VERSÃO ANTERIOR'}, arquivos)
}


def principal():
    grupo = None
    while True:
        if grupo:
            titulo, itens, executar = GRUPOS[grupo]
            abrir(titulo)
            for k, texto in itens.items():
                print(destaque(f' [{int(k):02}] ➮ ',36)+destaque(texto))
            mostrar(' [00] ➮ VOLTAR',33)
            mostrar(REGUA,35)
        else:
            limpar()
            mostrar('TURBOSCRIPT • ' + VERSAO + ' • ? = NÃO MEDIDO',36)
            print(painel(valores(), COR))
        op = ler('OPÇÃO')
        if not re.fullmatch('[0-9]{1,2}',op):
            op = '-'
        else:
            op = str(int(op))
        if op == '0':
            if grupo:
                grupo = None
                continue
            break
        try:
            if grupo and op in itens:
                abrir(itens[op])
                mostrar(executar(op),36)
            elif grupo:
                mostrar(INVALIDA,33)
            elif op in GRUPOS:
                grupo = op
                continue
            elif op == '3':
                mostrar(diagnostico('1'))
                mostrar(diagnostico('2'))
            elif op == '4':
                if confirmar('REMOVER SOMENTE O GESTOR? CONTAS E SERVIÇOS SERÃO MANTIDOS.'):
                    mostrar(instalar('remover'))
                    break
            elif op == '6':
                mostrar(sessoes())
            else:
                mostrar(INVALIDA,33)
        except Falha as erro:
            mostrar(str(erro),33)
        except (OSError, KeyError, ValueError, IndexError, OverflowError):
            mostrar('DADO INDISPONÍVEL OU VALOR INVÁLIDO. VERIFIQUE A OPERAÇÃO.',33)
        ler('ENTER PARA VOLTAR')


def main():
    catalogo(MANIFESTO)
    args = sys.argv[1:]
    if args == ['--resumo']:
        print(painel(valores(),COR))
    elif args == ['--diagnostico']:
        print(diagnostico_servicos())
    elif args == ['--versao']:
        print(VERSAO)
    elif args == ['--instalar']:
        mostrar(instalar('instalar'),36)
    elif args == ['--verificar']:
        status = verificar(Path.cwd()/'binarios-v1')
        mostrar(status)
        if not status.startswith('SHA-256 • 32/32 '):
            raise SystemExit(1)
    elif args:
        raise Falha('USE turboscript [--resumo | --diagnostico | --versao | --verificar | --instalar]')
    else:
        principal()


if __name__ == '__main__':
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print()
        raise SystemExit(130)
    except Falha as erro:
        raise SystemExit(destaque(str(erro),31))
    except (OSError, ValueError):
        raise SystemExit('OPERAÇÃO INTERROMPIDA. CONFIRA OS ARQUIVOS E AS PERMISSÕES.')
