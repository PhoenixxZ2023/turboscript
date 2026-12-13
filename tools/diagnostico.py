"""Teste interativo local do TurboScript. Sem rede, shell ou gravação de configurações."""
import hashlib
import os
from pathlib import Path
import re
import shutil
import sys
import time

# Dados da revisão para uso local
sys.path.insert(0, str(Path(__file__).resolve().parent))
from menu import ROOT, render
MANIFESTO = (ROOT / 'SHA256SUMS').read_bytes()


def tela(values):
    return render((ROOT / 'PandaScript/adm-lite/menu').read_bytes(), True, values)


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
