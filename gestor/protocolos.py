# Serviços próprios ficam restritos ao loopback. Unidades externas nunca são substituídas.
MODULOS = {
    '13': ('BHTTP', 'bilola-server', 'turboscript-bhttp.service'),
    '30': ('HCR', 'hcr-server', 'turboscript-hcr.service'),
    '31': ('BTUN', 'btun-server', 'btun-protocol.service'),
    '32': ('BADVPN UDPGW', 'badvpn-udpgw', 'turboscript-udpgw.service'),
}
PASTA = Path('/usr/local/lib/turboscript')
UNIDADES = Path('/etc/systemd/system')
RELEASE = 'https://github.com/PhoenixxZ2023/turboscript/releases/download/binarios-v1/'
LIMITE = 8 * 1024 * 1024


def artefato(chave):
    arch = {'x86_64':'amd64', 'aarch64':'arm64'}.get(os.uname().machine)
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
        with cliente.open(RELEASE + nome, timeout=30) as resposta:
            dados = resposta.read(LIMITE + 1)
    except (OSError, HTTPException) as erro:
        raise Falha('FALHA AO BAIXAR A PUBLICAÇÃO binarios-v1.') from erro
    mostrar(validar_binario(chave, dados))
    return dados


def porta(valor):
    if not re.fullmatch('[0-9]{1,5}', valor) or not 1 <= int(valor) <= 65535:
        raise Falha('PORTA INVÁLIDA.')
    return int(valor)


def modelo(chave, escuta, destino=None):
    nome, arquivo, _ = MODULOS[chave]
    local = porta(str(escuta))
    if local < 1024 or chave == '31':
        raise Falha('USE UMA PORTA LOCAL ENTRE 1024 E 65535 PARA UM SERVIÇO COMPATÍVEL.')
    if chave == '32':
        args = f'--listen-addr 127.0.0.1:{local}'
    else:
        ssh = porta(str(destino))
        if ssh == local:
            raise Falha('AS PORTAS DEVEM SER DIFERENTES.')
        args = f'--listen 127.0.0.1:{local} --target 127.0.0.1:{ssh}'
        if chave == '30':
            args += ' --transport plain --max-download-frame 16384 --download-poll-timeout 6s'
    return f"""[Unit]
Description=TurboScript {nome}
After=network.target

[Service]
Type=exec
DynamicUser=yes
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
PrivateDevices=yes
ProtectKernelTunables=yes
ProtectKernelModules=yes
ProtectControlGroups=yes
CapabilityBoundingSet=
RestrictAddressFamilies=AF_INET AF_INET6 AF_UNIX
ExecStart={PASTA/arquivo} {args}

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
    local = porta(ler('PORTA LOCAL DE ESCUTA [1024–65535]'))
    alvo = None if chave == '32' else porta(ler('PORTA SSH LOCAL [22]') or '22')
    config = modelo(chave, local, alvo)
    if not confirmar(f'INSTALAR {nome} EM 127.0.0.1:{local} SEM INICIAR?'):
        return CANCELADO
    seguro(UNIDADES, True)
    seguro(PASTA.parent, True)
    PASTA.mkdir(mode=0o755, exist_ok=True)
    seguro(PASTA, True)
    binario, unidade_local = PASTA/arquivo, UNIDADES/servico
    if existe(binario) or existe(unidade_local) or unidade(chave).get('LoadState') != 'not-found':
        raise Falha('JÁ EXISTEM ARQUIVOS OU UMA UNIDADE. NADA SUBSTITUÍDO.')
    dados = baixar(chave)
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
        portas = re.findall(rb'127\.0\.0\.1:([0-9]+)', dados)
        if len(portas) != (1 if chave == '32' else 2) or dados != modelo(chave, *(int(p) for p in portas)):
            raise Falha('UNIDADE DIFERENTE DO MODELO DO GESTOR.')
        mostrar('ESCUTA LOCAL • 127.0.0.1:' + portas[0].decode())
    if not estado.get('ExecStart','').startswith('{ path=' + str(caminho) + ' ;'):
        raise Falha('EXECUTÁVEL DA UNIDADE NÃO RECONHECIDO.')
    seguro(caminho)
    if caminho.stat().st_size > LIMITE or not caminho.stat().st_mode & 0o111:
        raise Falha('EXECUTÁVEL INVÁLIDO.')
    mostrar(validar_binario(chave, caminho.read_bytes()))
