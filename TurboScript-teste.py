"""Teste interativo local do TurboScript. Sem rede, shell ou gravação de configurações."""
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
PT = {'Libre': 'LIVRE', 'Usada': 'USADA', 'Uso RAM': 'USO RAM', 'Uso CPU': 'USO CPU',
      'Cache': 'CACHE', 'CONTROL USUARIOS': 'GERIR USUÁRIOS', 'HERRAMIENTAS': 'FERRAMENTAS',
      'OPTIMIZAR': 'OTIMIZAR', 'CONTADOR ONLINE USERS': 'USUÁRIOS ONLINE',
      'AUTOINICIAR SCRIPT': 'INÍCIO AUTOMÁTICO', 'ACTUALIZAR': 'ATUALIZAR', 'Salir': 'SAIR'}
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
    if not cor:
        return re.sub(r'\033\[[0-9;]*m', '', texto)
    return texto.replace('\033[0;', '\033[1;').replace('\033[3;', '\033[1;')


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


def resposta(op, v):
    if op == '1':
        return 'CONTAS SSH • CADASTRO, ALTERAÇÃO E EXCLUSÃO DESATIVADOS NESTE TESTE.'
    if op == '2':
        disco = shutil.disk_usage('/')
        return (f'RECURSOS • {os.cpu_count() or "?"} CPU LÓGICAS • RAM {v["mem_used_percent"]}\n'
                f'DISCO / • {disco.free/2**30:.1f} GiB LIVRES DE {disco.total/2**30:.1f} GiB')
    if op == '3':
        return f'MEMÓRIA USADA • {v["mem_used"]} DE {v["mem_total"]}\nNENHUM CACHE FOI LIMPO.'
    if op == '6':
        return sessoes()
    if op == '9':
        arch = {'x86_64':'amd64', 'aarch64':'arm64'}.get(os.uname().machine)
        if not arch:
            return 'ARQUITETURA SEM BINÁRIOS NO CATÁLOGO.'
        nomes = [n for n in catalogo(MANIFESTO) if n.endswith('-'+arch)]
        return f'CATÁLOGO • {arch.upper()} • {len(nomes)} ARQUIVOS\n' + '\n'.join(nomes)
    if op == '10':
        return f'BINARIOS-V1 • MANIFESTO SHA-256 CONFERIDO • {len(catalogo(MANIFESTO))} ENTRADAS\nNENHUM EXECUTÁVEL FOI BAIXADO OU TESTADO.'
    return {'4':'DESINSTALAÇÃO DESATIVADA.', '7':'MÓDULOS EXPERIMENTAIS DESATIVADOS.',
            '8':'INÍCIO AUTOMÁTICO INALTERADO.'}.get(op, 'OPÇÃO INVÁLIDA.')


def main():
    cor = sys.stdout.isatty() and os.getenv('TERM') != 'dumb' and 'NO_COLOR' not in os.environ
    catalogo(MANIFESTO)
    while True:
        v = valores()
        if cor:
            print('\033[2J\033[H', end='')
        print('TURBOSCRIPT • SOMENTE LEITURA • ? = NÃO MEDIDO')
        print(painel(v, cor))
        if '--resumo' in sys.argv:
            return
        op = input('OPÇÃO ➮ ').strip()
        if op in ('0','00'):
            return
        if re.fullmatch(r'0[1-9]', op):
            op = op[1:]
        print(resposta(op, v))
        input('ENTER PARA VOLTAR ')


if __name__ == '__main__':
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print()
    except (OSError, ValueError) as error:
        raise SystemExit(str(error))
