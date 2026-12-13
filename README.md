# **TURBOSCRIPT • GERENCIADOR DE VPS**

**PORTUGUÊS DO BRASIL • UBUNTU 22.04 • 1.0.0-RC2**

**ESTA VERSÃO INSTALA O GESTOR LOCAL E ADMINISTRA CONTAS REAIS DO LINUX.** A opção **09** permite instalar BHTTP, HCR e BadVPN para uso local e administrar uma instalação compatível do BTUN. Mantenha acesso ao console de recuperação. [Veja os testes no Ubuntu 22.04](https://github.com/PhoenixxZ2023/turboscript/actions/runs/49175116354).

## **INSTALAÇÃO COM WGET OU CURL**

Entre como administrador em uma VPS Ubuntu 22.04 com Python 3 e `sha256sum`. Escolha **um** dos comandos abaixo. A instalação verifica o SHA-256 antes de executar o arquivo e não ativa serviços de rede. Se já existir um comando `menu`, ele será preservado.

### **WGET**

```bash
(
  set -e
  arquivo=$(mktemp)
  trap 'rm -f -- "$arquivo"' EXIT
  wget -qO "$arquivo" https://raw.githubusercontent.com/PhoenixxZ2023/turboscript/650269d197e8c02dcf687413d4f325b7c1e6c1b1/turboscript.py
  printf '%s  %s\n' '45e930cbffce2e5daee4ea1502943a64e36efb0c523f0cf740c07c1e5dc1d303' "$arquivo" | sha256sum -c -
  /usr/bin/python3 -I -B "$arquivo" --instalar
)
```

### **CURL**

```bash
(
  set -e
  arquivo=$(mktemp)
  trap 'rm -f -- "$arquivo"' EXIT
  curl -fsSL -o "$arquivo" https://raw.githubusercontent.com/PhoenixxZ2023/turboscript/650269d197e8c02dcf687413d4f325b7c1e6c1b1/turboscript.py
  printf '%s  %s\n' '45e930cbffce2e5daee4ea1502943a64e36efb0c523f0cf740c07c1e5dc1d303' "$arquivo" | sha256sum -c -
  /usr/bin/python3 -I -B "$arquivo" --instalar
)
```

## **ABRIR O PAINEL**

```bash
turboscript
```

O comando `menu` também funciona quando estava disponível para o TurboScript. Para consultar os dados sem instalar nada, use `python3 -I -B turboscript.py --resumo` na pasta do projeto.

## **FUNÇÕES DISPONÍVEIS**

| **OPÇÃO** | **FUNÇÃO** |
|---|---|
| **01** | Criar, listar, renovar, bloquear, desbloquear e remover contas próprias. Alterar a senha com o utilitário local do Linux. |
| **02, 03 E 07** | Consultar processador, memória, disco, swap, tráfego, TCP, hora e tempo ligado. |
| **04** | Remover o programa e seu atalho. As contas e os serviços permanecem. |
| **06** | Contar sessões SSH registradas no systemd-logind. Túneis sem sessão registrada podem ficar de fora. |
| **08** | Ativar ou desativar a inicialização dos serviços compatíveis pelo systemd. |
| **09** | Consultar o OpenSSH. Instalar stunnel4 e sslh pelo APT do Ubuntu 22.04, iniciar, parar e reiniciar serviços com confirmação. Consulte os protocolos abaixo. |
| **10** | Consultar versão, hashes e arquitetura, conferir arquivos locais e restaurar a versão anterior do gestor. |
| **00** | Voltar ou sair. |

## **PROTOCOLOS DA OPÇÃO 09**

| **OPÇÃO** | **SERVIÇO** | **ARQUITETURAS** |
|---|---|---|
| **13** | BHTTP local | AMD64 e ARM64 |
| **30** | HCR local | AMD64 |
| **31** | BTUN já instalado | AMD64 e ARM64 |
| **32** | BadVPN UDPGW local | AMD64 e ARM64 |

Para BHTTP, HCR ou BadVPN, escolha uma porta livre de 1024 a 65535. Para BHTTP e HCR, informe também a porta do SSH local. Ao confirmar com **S**, o gestor baixa apenas o binário necessário, verifica o SHA-256 e cria uma unidade própria com usuário dinâmico. Volte à mesma opção e escolha **1** para iniciar. Use **2** para parar, **3** para reiniciar e o menu **08** para definir a inicialização automática.

**O endereço de escuta é 127.0.0.1.** Clientes externos não podem se conectar diretamente. O gestor mantém as unidades anteriores de BHTTP e HCR separadas. A remoção do gestor preserva os serviços.

**BTUN** exige a unidade original compatível `btun-protocol.service`, o binário publicado, o dispositivo TUN, a configuração em `/etc/btun/server.env` e o perfil PAM em `/etc/pam.d/btun`. A opção 31 verifica esses pré-requisitos e o arquivo da unidade antes de permitir o controle. A configuração de rede, o roteamento e a autenticação continuam sob responsabilidade do administrador. A opção 31 não instala BTUN numa VPS nova.

## **PRIMEIRA CONTA**

1. Escolha **01 → 01** e informe um nome como `ts_joao`. Apenas nomes com o prefixo `ts_` são aceitos.
2. Escolha o prazo em dias e confirme com **S**. A conta nasce bloqueada e sem shell interativo. O Linux solicita a senha e a confirmação sem exibi-las.
3. Se a definição de senha for interrompida, use **01 → 03** e depois **01 → 07**. Confira o cadastro em **01 → 04**.

A data indica o primeiro dia sem acesso, em UTC. O bloqueio usa a expiração da conta e não encerra sessões abertas. O programa gerencia apenas contas próprias com grupo privado, sem grupos adicionais e com `nologin`. Não cria diretórios pessoais. O acesso SSH depende da política do servidor. Não há alteração automática de SSH, PAM, firewall ou autenticação de root.

## **ATUALIZAÇÃO E REMOÇÃO**

Repita a instalação usando o comando correspondente à nova versão. Quando o arquivo muda, o programa guarda a versão anterior. Para restaurá-la, use **10 → 05**. O gestor fica em `/usr/local/bin/turboscript`. Se desejar remover as contas, faça isso antes de retirar o programa.

## **LIMITES DESTA ENTREGA**

- **Os testes abrangem o gestor, as contas do Linux, a instalação em contêiner e operações simuladas de serviços.** Não validam uma conexão SSH externa, tráfego de clientes, portas ou o funcionamento completo do systemd numa VPS.
- A instalação pelo APT pode ativar serviços e abrir portas. Revise a configuração e os certificados antes do uso. O gestor não altera o firewall nem configura roteamento ou certificados.
- Os [32 binários legados](https://github.com/PhoenixxZ2023/turboscript/releases/tag/binarios-v1) podem ser conferidos em `binarios-v1` no diretório atual com a opção **10 → 03**. A existência de um arquivo no catálogo não significa que ele esteja disponível no menu. O SHA-256 confirma integridade, sem certificar a segurança do código.
- **Não execute os arquivos administrativos antigos das pastas PandaScript e SCRIPTS.** Há credenciais expostas em versões legadas, que precisam ser revogadas. Os comandos acima usam somente o novo gestor. O [painel de demonstração anterior](docs/TESTE.md) continua separado.

## **CRÉDITOS**

Projeto baseado no PandaScript de [PandaHL001](https://t.me/PandaHL001) e no trabalho de Henry Chumo (@ChumoGH).
