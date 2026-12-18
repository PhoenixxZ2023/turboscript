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
