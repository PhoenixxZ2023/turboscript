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
PT = {'Bad/VPN':'BADVPN', 'TCP-SPEED':'TCP', 'Libre': 'LIVRE', 'Usada': 'USADA', 'Uso RAM': 'USO RAM', 'Uso CPU': 'USO CPU',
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


def resposta(op, v):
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


# A demonstração mantém os cadastros apenas em memória.
from datetime import date, timedelta
import stat

GRUPOS = {
    '1': ('USUÁRIOS SSH • SIMULAÇÃO', {
        1:'ADICIONAR USUÁRIO', 2:'REMOVER USUÁRIO', 3:'EDITAR USUÁRIO',
        4:'LISTAR CADASTROS', 5:'SESSÕES SSH DA VPS', 6:'EDITAR AVISO DE ENTRADA',
        7:'BUSCAR USUÁRIO', 8:'BLOQUEAR OU DESBLOQUEAR', 9:'RESUMO DOS CADASTROS',
        10:'CONTROLE PELO TELEGRAM', 11:'CONSULTAR ESTADO DA CONTA',
        12:'CRIAR USUÁRIO V2RAY', 13:'LIMITE DE SESSÕES', 14:'HISTÓRICO DE ALTERAÇÕES'}),
    '2': ('FERRAMENTAS', {
        1:'BLOQUEIO DE TORRENT E PALAVRAS-CHAVE', 2:'SENHA DA VULTR',
        3:'BADVPN • JOGOS E VIDEOCHAMADAS', 4:'ACELERAÇÃO TCP • BBR',
        5:'PROTEÇÃO DE IP • FAIL2BAN', 6:'DADOS DA VPS', 7:'TESTE DE VELOCIDADE',
        8:'COMPARTILHAR ARQUIVO', 9:'GERADOR DE PAYLOAD', 10:'DOMÍNIOS • ULTRA HOST',
        11:'CAPTURA DE SUBDOMÍNIOS', 12:'REINICIAR VPS'}),
    '7': ('FERRAMENTAS EXPERIMENTAIS', {
        1:'SERVIÇOS E PROTOCOLOS', 2:'LIMPEZA AUTOMÁTICA', 3:'ALTERAR SENHA ROOT',
        4:'SUPORTE A TLS 1.3', 5:'MEMÓRIA DE TROCA • SWAP', 6:'LIMITE DE SESSÕES',
        7:'COMPATIBILIDADE SSH E DROPBEAR', 8:'TROJAN DIRETO',
        9:'SENHA ROOT • AMAZON E GOOGLE CLOUD', 10:'TRÁFEGO TOTAL DA VPS',
        12:'DNS PARA NETFLIX', 13:'REPOSITÓRIOS DO UBUNTU', 14:'FUSO HORÁRIO',
        15:'INSTALAR GO', 16:'GERADOR DE PAYLOAD', 17:'ACELERAÇÃO TCP • BBR',
        20:'DIAGNÓSTICO DA VPS'}),
    '9': ('PROTOCOLOS E SERVIÇOS • SIMULAÇÃO', dict(enumerate((
        'OPENSSH','DROPBEAR','ALTERAR SENHA','SSL/TLS','SHADOWSOCKS-R',
        'SHADOWSOCKS','PROXY PYTHON','V2RAY V2','UDP HYSTERIA','TROJAN-GO',
        'SERVIDOR PSIPHON','DNS SOBRE TCP','BHTTP • DTUNNEL','SLOWDNS','SSL PARA PYTHON',
        'MULTIPLEXAÇÃO SSLH','WEBSOCKET','SOCKS5','UDP PERSONALIZADO','FERRAMENTAS EXPERIMENTAIS',
        'BLOQUEAR TORRENT','BADVPN','TCP • BBR','FAIL2BAN','TESTE DE VELOCIDADE',
        'DADOS DA VPS','SENHA DA VULTR','BLOQUEAR ANÚNCIOS','ATOKEN','HTTP CUSTOM • HCR'), 1))),
    '10': ('ATUALIZAÇÃO E INTEGRIDADE', {1:'CONFERIR MANIFESTO SHA-256',
        2:'ARQUIVOS PARA ESTA ARQUITETURA', 3:'VERIFICAR BINÁRIOS LOCAIS'})
}
COR = sys.stdout.isatty() and os.getenv('TERM') != 'dumb' and 'NO_COLOR' not in os.environ
REGUA = '━' * 55
INVALIDA = 'OPÇÃO INVÁLIDA.'
BLOQUEADA = 'AÇÃO INDISPONÍVEL NO TESTE. A VPS NÃO FOI ALTERADA.'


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


def pergunta_dias():
    valor = ler('VALIDADE EM DIAS [30]') or '30'
    if not re.fullmatch(r'[0-9]{1,4}', valor) or not 1 <= int(valor) <= 3650:
        raise ValueError('USE DE 1 A 3650 DIAS.')
    return timedelta(days=int(valor))


def linha(nome, conta):
    vence = conta['vence']
    situacao = 'BLOQUEADA' if conta['bloqueio'] else ('VENCIDA' if vence <= date.today() else 'ATIVA')
    return f"{nome} • {conta['tipo']} • {situacao}\nVENCE EM {vence:%d/%m/%Y} • LIMITE {conta['limite']}"


class Ensaio:
    def __init__(self):
        self.contas = {}
        self.historico = []
        self.ativos = set()
        self.aviso = ''

    def registrar(self, nome, acao):
        self.historico.append(f'{nome} • {acao}')
        return self.historico[-1] + ' • SIMULAÇÃO'

    def usuario(self, n):
        if n == 4:
            return '\n'.join(linha(k, v) for k, v in sorted(self.contas.items())) or 'NENHUM CADASTRO DE TESTE.'
        if n == 5:
            return sessoes()
        if n == 6:
            aviso = ler('AVISO DE TESTE • ATÉ 100 CARACTERES')
            if not aviso.isprintable() or len(aviso) > 100:
                return 'AVISO INVÁLIDO.'
            self.aviso = aviso
            return 'PRÉVIA DO AVISO\n' + aviso
        if n == 9:
            bloqueadas = sum(c['bloqueio'] for c in self.contas.values())
            return f'CADASTROS {len(self.contas)} • BLOQUEADOS {bloqueadas}\nAVISO • {self.aviso or "SEM AVISO"}'
        if n == 10:
            return BLOQUEADA
        if n == 14:
            return '\n'.join(self.historico[-20:]) or 'NENHUMA ALTERAÇÃO NESTA SESSÃO.'
        nome = ler('NOME DE TESTE • ENTER CANCELA')
        if not nome:
            return 'CANCELADO.'
        if not re.fullmatch(r'[a-zA-Z][a-zA-Z0-9_.-]{0,30}', nome):
            return 'NOME INVÁLIDO. USE LETRAS SEM ACENTO, NÚMEROS, PONTO, HÍFEN OU SUBLINHADO.'
        if n in (1, 12):
            if nome in self.contas:
                return 'NOME JÁ CADASTRADO.'
            self.contas[nome] = dict(tipo='SSH' if n == 1 else 'V2RAY',
                                    vence=date.today()+pergunta_dias(), bloqueio=False, limite=1)
            return self.registrar(nome, 'CONTA CRIADA') + '\n' + linha(nome, self.contas[nome])
        conta = self.contas.get(nome)
        if not conta:
            return 'CADASTRO DE TESTE NÃO ENCONTRADO.'
        if n == 2:
            if ler('REMOVER DO TESTE? [S/N] • ENTER CANCELA').lower() != 's':
                return 'CANCELADO.'
            del self.contas[nome]
            return self.registrar(nome, 'CONTA REMOVIDA')
        if n == 3:
            modo = ler('[1] RENOVAR A PARTIR DE HOJE  [2] SOMAR DIAS  [3] DESCONTAR DIAS')
            if modo not in ('1', '2', '3'):
                return INVALIDA
            dias = pergunta_dias()
            base = date.today() if modo == '1' else conta['vence']
            conta['vence'] = base-dias if modo == '3' else base+dias
            self.registrar(nome, 'VALIDADE ALTERADA')
        if n == 8:
            conta['bloqueio'] = not conta['bloqueio']
            self.registrar(nome, 'BLOQUEADA' if conta['bloqueio'] else 'DESBLOQUEADA')
        if n == 13:
            limite = ler('LIMITE DE SESSÕES • 1 A 99')
            if not re.fullmatch(r'[1-9][0-9]?', limite):
                return 'LIMITE INVÁLIDO.'
            conta['limite'] = int(limite)
            self.registrar(nome, 'LIMITE ALTERADO')
        return linha(nome, conta)

    def acao(self, grupo, n):
        if grupo == '1':
            return self.usuario(n)
        if grupo == '10':
            if n == 3:
                return verificar(Path.cwd() / 'binarios-v1')
            return resposta('10' if n == 1 else '9', valores())
        if (grupo, n) in [('2', 6), ('7', 20), ('9', 26)]:
            return resposta('2', valores())
        if grupo == '7' and n == 5:
            dados = dict(re.findall(r'^(SwapTotal|SwapFree):\s+(\d+)', (PROC/'meminfo').read_text(), re.M))
            return f"SWAP TOTAL • {int(dados['SwapTotal'])/1024:.0f} MiB\nSWAP LIVRE • {int(dados['SwapFree'])/1024:.0f} MiB"
        if grupo == '7' and n == 10:
            trafego = [l.split(':', 1)[1].split() for l in (PROC/'net/dev').read_text().splitlines()
                       if ':' in l and l.split(':')[0].strip() != 'lo']
            entrada, saida = (sum(int(l[i]) for l in trafego) / 2**20 for i in (0, 8))
            return f'INTERFACES SEM LOOPBACK • CONTADORES ACUMULADOS\nRECEBIDO {entrada:.1f} MiB • ENVIADO {saida:.1f} MiB'
        if grupo == '7' and n == 14:
            return 'FUSO HORÁRIO • ' + time.strftime('%Z %z')
        if (grupo, n) in [('2', 4), ('7', 17), ('9', 23)]:
            atual = (PROC/'sys/net/ipv4/tcp_congestion_control').read_text().strip()
            return 'CONTROLE DE CONGESTIONAMENTO TCP • ' + atual.upper()
        if grupo == '9' and n not in (3, 20, 25, 27):
            if n in self.ativos:
                self.ativos.remove(n)
                return 'DESATIVADO NA SIMULAÇÃO. A VPS NÃO FOI ALTERADA.'
            self.ativos.add(n)
            return 'ATIVADO NA SIMULAÇÃO. NENHUM SERVIÇO FOI INSTALADO.'
        return BLOQUEADA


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


def opcao():
    valor = ler('OPÇÃO')
    if valor.upper() in ('A', 'P'):
        return valor.upper()
    return str(int(valor)) if re.fullmatch(r'[0-9]{1,2}', valor) else '-'


def main():
    catalogo(MANIFESTO)
    teste = Ensaio()
    telas = []
    pagina = 0
    while True:
        if telas:
            grupo = telas[-1]
            titulo, itens = GRUPOS[grupo]
            abrir(titulo)
            altura = shutil.get_terminal_size((80, 40)).lines if sys.stdout.isatty() else 40
            limite = max(4, altura - 9)
            paginas = (len(itens) + limite - 1) // limite
            pagina %= paginas
            for n, nome in list(itens.items())[pagina*limite:(pagina+1)*limite]:
                marca = ' [ATIVO]' if grupo == '9' and n in teste.ativos else ''
                print(destaque(f' [{n:02}] ➮ ', 36) + destaque(nome + marca))
            if paginas > 1:
                mostrar(f' PÁGINA {pagina+1}/{paginas} • [A] ANTERIOR • [P] PRÓXIMA', 33)
            mostrar(' [00] ➮ VOLTAR', 33)
            mostrar(REGUA, 35)
        else:
            limpar()
            mostrar('TURBOSCRIPT • TESTE • ? = NÃO MEDIDO', 36)
            print(painel(valores(), COR))
            if '--resumo' in sys.argv:
                return
            mostrar('DADOS REAIS DA VPS • ALTERAÇÕES SIMULADAS', 33)
        op = opcao()
        if telas and paginas > 1 and op in ('A', 'P'):
            pagina += 1 if op == 'P' else -1
            continue
        if op == '0':
            pagina = 0
            if not telas:
                return
            telas.pop()
            continue
        if not telas and op in GRUPOS:
            telas.append(op)
            continue
        try:
            if telas:
                n = int(op) if op.isdigit() else -1
                destino = {('7', 1): '9', ('9', 20): '7'}.get((grupo, n))
                if destino:
                    pagina = 0
                    telas = [destino] if destino in telas else telas + [destino]
                    continue
                if n in itens:
                    abrir(itens[n])
                    resultado = teste.acao(grupo, n)
                else:
                    resultado = INVALIDA
            else:
                abrir('TURBOSCRIPT • TESTE')
                resultado = resposta(op, valores())
        except (KeyError, OSError, IndexError, OverflowError):
            resultado = 'DADO INDISPONÍVEL NESTE SISTEMA.'
        except ValueError:
            resultado = 'VALOR INVÁLIDO. CONFIRA OS DADOS.'
        mostrar(resultado, 33 if resultado in (INVALIDA, BLOQUEADA) else 36)
        ler('ENTER PARA VOLTAR')


if __name__ == '__main__':
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print()
    except (OSError, ValueError):
        raise SystemExit(destaque('NÃO FOI POSSÍVEL VALIDAR O MENU OU O MANIFESTO.', 31))
