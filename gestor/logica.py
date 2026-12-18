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
