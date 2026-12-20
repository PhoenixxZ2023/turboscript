# **TURBOSCRIPT • GERENCIADOR DE VPS**

**PORTUGUÊS DO BRASIL • UBUNTU 22.04 • 1.0.0-RC6**

**ESTA VERSÃO INSTALA O GESTOR LOCAL E ADMINISTRA CONTAS REAIS DO LINUX.** A opção **09** permite instalar Proxy Python, WebSocket, BHTTP, SSH_XHTTP, HCR, SlowDNS, BadVPN e BTUN local com os pré-requisitos descritos abaixo. Mantenha acesso ao console de recuperação. [Veja os testes no Ubuntu 22.04](https://github.com/PhoenixxZ2023/turboscript/actions/runs/49243012395).

## **INSTALAÇÃO COM WGET OU CURL**

Entre como administrador em uma VPS Ubuntu 22.04 com Python 3, `sha256sum`, certificados CA, OpenSSL e iproute2. Escolha **um** dos comandos abaixo. A instalação verifica o SHA-256 antes de executar o arquivo e não ativa serviços de rede. Se já existir um comando `menu`, ele será preservado.

### **WGET**

```bash
(
  set -e
  arquivo=$(mktemp)
  trap 'rm -f -- "$arquivo"' EXIT
  wget -qO "$arquivo" https://raw.githubusercontent.com/PhoenixxZ2023/turboscript/4161e4a12a09d7e0b81cf6ecb72bb2e90bacf4ab/turboscript.py
  printf '%s  %s\n' '37d17bb7912d95909fe18e7a0484ab5332ae92548456de63be5a08ee7f3d6983' "$arquivo" | sha256sum -c -
  /usr/bin/python3 -I -B "$arquivo" --instalar
)
```

### **CURL**

```bash
(
  set -e
  arquivo=$(mktemp)
  trap 'rm -f -- "$arquivo"' EXIT
  curl -fsSL -o "$arquivo" https://raw.githubusercontent.com/PhoenixxZ2023/turboscript/4161e4a12a09d7e0b81cf6ecb72bb2e90bacf4ab/turboscript.py
  printf '%s  %s\n' '37d17bb7912d95909fe18e7a0484ab5332ae92548456de63be5a08ee7f3d6983' "$arquivo" | sha256sum -c -
  /usr/bin/python3 -I -B "$arquivo" --instalar
)
```

## **ABRIR O PAINEL**

```bash
turboscript
```

O comando `menu` também funciona quando estava disponível para o TurboScript. Para consultar os dados sem instalar nada, use `python3 -I -B turboscript.py --resumo` na pasta do projeto.

## **DIAGNÓSTICO SEM ALTERAÇÕES**

Use **07 → 07** ou o comando abaixo para conferir dependências, serviços e requisitos de BTUN. Como administrador, o relatório também confere a integridade e a escuta dos módulos locais ativos. A consulta não baixa arquivos nem inicia serviços. O relatório omite IPs, usuários e senhas.

```bash
turboscript --diagnostico
```

## **FUNÇÕES DISPONÍVEIS**

| **OPÇÃO** | **FUNÇÃO** |
|---|---|
| **01** | Criar, listar, renovar, bloquear, desbloquear e remover contas próprias. Alterar a senha com o utilitário local do Linux. |
| **02, 03 E 07** | Consultar processador, memória, disco, swap, tráfego, TCP, hora e tempo ligado. |
| **04** | Remover o programa e seu atalho. As contas e os serviços permanecem. |
| **06** | Contar sessões SSH registradas no systemd-logind. Túneis sem sessão registrada podem ficar de fora. |
| **08** | Ativar ou desativar a inicialização dos serviços compatíveis pelo systemd. |
| **09** | Consultar OpenSSH e Dropbear, administrar serviços e instalar módulos ou pacotes compatíveis. |
| **10** | Consultar versão, hashes e arquitetura, conferir arquivos locais e restaurar a versão anterior do gestor. |
| **00** | Voltar ou sair. |

## **PROTOCOLOS DA OPÇÃO 09**

| **OPÇÃO** | **SERVIÇO** | **ARQUITETURAS** |
|---|---|---|
| **07** | Proxy Python local | AMD64 e ARM64 |
| **13** | BHTTP local | AMD64 e ARM64 |
| **14** | SSH_XHTTP com TLS local | AMD64 e ARM64 |
| **15** | SlowDNS já instalado como `slowdns.service` | Conforme a instalação |
| **17** | WebSocket local com Websockify | AMD64 e ARM64 |
| **30** | HCR local | AMD64 e ARM64 |
| **31** | BTUN já instalado | AMD64 e ARM64 |
| **32** | BadVPN UDPGW local | AMD64 e ARM64 |
| **33** | BTUN local com TUN e PAM preparados | AMD64 e ARM64 |
| **34** | SlowDNS local | AMD64 e ARM64 |
| **35** | Preparar a interface TUN do BTUN | AMD64 e ARM64 |

**HCR** • O módulo 30 usa [TurboGH compat1](https://github.com/PhoenixxZ2023/TurboGH/releases/tag/turbogh-9) com SHA-256 fixado por arquitetura. Em uma instalação existente, atualize o gestor e entre em **09 → 30**. Pare o serviço com **02**, atualize com **07**, inicie com **01** e confira com **06**. As portas são preservadas. A parada interrompe sessões. O serviço continua local e sem TLS.

**INSTALAÇÃO DOS MÓDULOS LOCAIS** • Escolha uma porta livre de 1024 a 65535. Para Proxy Python, WebSocket, BHTTP, SSH_XHTTP, SlowDNS e HCR, informe também a porta SSH local. Confirme com **S**. O gestor confere o SHA-256 e cria a unidade sem iniciar. Os programas Python das opções 07 e 17 vêm no instalador. Os binários independentes vêm do GitHub Releases. As unidades próprias escutam em **127.0.0.1**. Clientes externos não podem acessá-las diretamente.

**PROXY PYTHON E WEBSOCKET** • A opção 07 encaminha TCP para a porta SSH local escolhida. A 17 usa WebSocket binário para o mesmo tipo de destino e oferece instalar `websockify` pelo APT se necessário. A remoção da unidade preserva o pacote do sistema. Não é preciso instalar o cliente de testes.

**SLOWDNS** • A opção **15** controla apenas uma unidade `slowdns.service` existente. A opção **34** instala `turboscript-slowdns.service` em UDP local. Informe o domínio do serviço e as portas. O gestor cria a chave X25519 na VPS e preserva a chave existente. O submenu **04** permite alterar o domínio e as portas. A opção **07** exibe somente a chave pública. A chave privada em `/usr/local/lib/turboscript/slowdns.key` permanece na VPS após remover o módulo. O gestor não modifica a zona DNS nem abre portas externas.

**CONTROLE DOS MÓDULOS PRÓPRIOS** • Volte ao módulo para iniciar (**01**), parar (**02**), reiniciar (**03**), alterar portas (**04**), remover (**05**) ou verificar a porta e o processo (**06**). Pare o serviço antes de trocar portas. Para remover, pare o serviço e desative o início automático no menu **08**. A remoção do módulo não altera contas.

**SSH_XHTTP** • A instalação cria um certificado autoassinado local válido por 365 dias. A chave fica em `/usr/local/lib/turboscript/xhttp.key` com permissão 0600. A remoção preserva a chave e o certificado. A renovação é manual.

**PREPARAR TUN (35)** • Requer `/dev/net/tun` e [perfil PAM dedicado configurado pelo administrador](#pam-dedicado-ao-btun). Com confirmação, o gestor cria a conta de sistema sem shell se necessário e prepara a interface até a próxima reinicialização. Se a rede conflitar com uma rota IPv4, o gestor interrompe a operação. Uma interface existente é preservada. Em caso de falha, o gestor tenta remover a interface recém-criada e mantém a conta. A preparação não instala autenticação, NAT ou encaminhamento de tráfego. Após reiniciar, repita a opção **35** e inicie o serviço em **33**. Só habilite o início automático se outro mecanismo recriar a interface no boot.

**BTUN LOCAL (33)** • Exige dispositivo TUN, conta de serviço sem privilégios `ts-btun`, perfil PAM dedicado `/etc/pam.d/turboscript-btun` compatível com essa conta e interface TUN persistente `tsbtun0`, ativa, pertencente à conta e com endereço 10.77.0.1/16. A opção verifica esses pré-requisitos antes da instalação. A escuta TCP e UDP não comprova login ou tráfego de clientes.

**PACOTES E SERVIÇOS EXISTENTES** • As opções 01 e 02 apenas consultam OpenSSH e Dropbear. A 09 controla uma unidade Xray existente. OpenVPN, Stunnel, Squid, V2Ray, Shadowsocks, SSLH, Dante, Fail2ban e Nginx dependem dos pacotes e das unidades disponíveis no Ubuntu. A opção **04** dos pacotes instalados consulta arquivos padrão, permissões e versão sem exibir o conteúdo dos arquivos. Nginx, Squid, Dante e Fail2ban usam os validadores dos pacotes. V2Ray e Shadowsocks recebem uma verificação de formato JSON estrito. Os demais recebem verificação de presença e permissões.

A opção **05** chama `dpkg-reconfigure` para o pacote escolhido. O assistente varia por pacote e pode não fazer perguntas. A operação pode reiniciar serviços, interromper conexões ou alterar arquivos e não é revertida pela restauração do painel. A instalação pelo APT não cria perfis de clientes.

**BTUN** exige a unidade original compatível `btun-protocol.service`, o binário publicado, o dispositivo TUN, a configuração em `/etc/btun/server.env` e o perfil PAM em `/etc/pam.d/btun`. A opção 31 verifica esses pré-requisitos e o arquivo da unidade antes de permitir o controle. A configuração de rede, o roteamento e a autenticação continuam sob responsabilidade do administrador. A opção 31 não instala BTUN numa VPS nova.

## **PRIMEIRA CONTA**

1. Escolha **01 → 01** e informe um nome como `ts_joao`. Apenas nomes com o prefixo `ts_` são aceitos.
2. Escolha o prazo em dias e confirme com **S**. A conta nasce bloqueada e sem shell interativo. O Linux solicita a senha e a confirmação sem exibi-las.
3. Se a definição de senha for interrompida, use **01 → 03** e depois **01 → 07**. Confira o cadastro em **01 → 04**.

A data indica o primeiro dia sem acesso, em UTC. O bloqueio usa a expiração da conta e não encerra sessões abertas. O programa gerencia apenas contas próprias com grupo privado, sem grupos adicionais e com `nologin`. Não cria diretórios pessoais. O acesso SSH depende da política do servidor. Não há alteração automática de SSH, PAM, firewall ou autenticação de root.

## **ATUALIZAÇÃO E REMOÇÃO**

Repita a instalação usando o comando correspondente à nova versão. Quando o arquivo muda, o programa guarda a versão anterior. Para restaurá-la, use **10 → 05**. O gestor fica em `/usr/local/bin/turboscript`. Se desejar remover as contas, faça isso antes de retirar o programa.

## **LIMITES DESTA ENTREGA**

- **Gestor e protocolos locais.** Os testes do gestor incluem contas descartáveis, instalação, operações simuladas do systemd e tráfego TCP/WebSocket em loopback. BHTTP, SSH_XHTTP, SlowDNS e BadVPN têm verificações de escuta local; isso não comprova compatibilidade com todas as variantes de protocolo ou com um cliente Android. O HCR compat1 está disponível para AMD64 e ARM64.
- **BTUN local.** A [validação em VMs AMD64 e ARM64](https://github.com/PhoenixxZ2023/turboscript/actions/runs/49277044194) confirmou o SHA-256 do binário, acesso PAM, recusa de senha incorreta e de conta vencida, tráfego ICMP de ida e volta por TCP e UDP e retomada após reinício do serviço. O teste usa interface TUN em rede sem rota padrão; não mede saída para a internet, desempenho ou conexão em uma VPS real e no Android.
- A instalação pelo APT pode ativar serviços e abrir portas. Revise a configuração e os certificados antes do uso. Os módulos locais não modificam o firewall ou o roteamento. Pacotes de terceiros podem alterar serviços e regras da VPS.
- Os [32 binários legados](https://github.com/PhoenixxZ2023/turboscript/releases/tag/binarios-v1) podem ser conferidos em `binarios-v1` no diretório atual com a opção **10 → 03**. A existência de um arquivo no catálogo não significa que ele esteja disponível no menu. O SHA-256 confirma integridade, sem certificar a segurança do código.
- **Não execute os arquivos administrativos antigos das pastas PandaScript e SCRIPTS.** Há credenciais expostas em versões legadas, que precisam ser revogadas. Os comandos acima usam somente o novo gestor. O [painel de demonstração anterior](docs/TESTE.md) continua separado.

## **CRÉDITOS**

Projeto baseado no PandaScript de [PandaHL001](https://t.me/PandaHL001) e no trabalho de Henry Chumo (@ChumoGH).

## **PAM DEDICADO AO BTUN**

**OPCIONAL • UBUNTU 22.04 COM SYSTEMD** — Após instalar o painel, execute o bloco abaixo como root antes de preparar a TUN. O pacote `pamtester` precisa estar disponível no APT. Use uma VPS descartável na primeira validação.

```bash
(
  set -eu
  arquivo=$(mktemp)
  trap 'rm -f -- "$arquivo"' EXIT
  curl -fsSL https://raw.githubusercontent.com/PhoenixxZ2023/turboscript/4834273f8ae28f7ae34192fbeea5ad690654edad/tools/pam_btun.py -o "$arquivo"
  printf '%s  %s\n' '2d74534b792a10d9446431225f6b746bd76a2e8167a5c61b115232e1e8e620dc' "$arquivo" | sha256sum -c -
  apt-get update
  apt-get install -y --no-install-recommends pamtester
  /usr/bin/python3 -I -B "$arquivo" instalar
  systemctl is-active turboscript-btun-pam.socket
)
```

**USO** — Aguarde `active`. Escolha **09 → 35** para preparar a TUN e **09 → 33** para o BTUN local. O BTUN continua local. O instalador preserva configurações diferentes e cria a conta de serviço `ts-btun` se necessário. O socket inicia com o sistema. A interface TUN precisa ser preparada novamente após reiniciar. Os dois painéis usam a mesma faixa de rede para a TUN. Teste um por vez em VPS separadas.

**AUTENTICAÇÃO** — Use a senha Linux da conta criada pelo próprio painel, com grupo privado e sem grupos extras. O perfil `/etc/pam.d/turboscript-btun` encaminha a verificação por socket Unix exclusivo para um processo local temporário, executado como root. Ele valida o cadastro e exige autenticação e aprovação da conta pelo PAM local (`pam_unix`). Não há chave compartilhada, token HMAC ou alteração em `/etc/pam.d/sshd`. A senha deve ter de 1 a 511 bytes, sem quebra de linha. Bloquear uma conta impede novas autenticações. As sessões abertas continuam ativas.

**DESATIVAR** — Pare primeiro o BTUN no painel. Execute `systemctl disable --now turboscript-btun-pam.socket` para bloquear novas verificações. Os perfis continuam instalados. Para reativar, execute `systemctl enable --now turboscript-btun-pam.socket`. A remoção do painel não remove este complemento.
