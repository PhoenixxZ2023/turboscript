# **TURBOSCRIPT • GERENCIADOR DE VPS**

**PORTUGUÊS DO BRASIL • UBUNTU 22.04 • 1.0.0-RC1**

**ESTA VERSÃO INSTALA O GESTOR LOCAL E ADMINISTRA CONTAS REAIS DO LINUX.** A integração completa dos protocolos legados continua pendente. Use uma VPS de homologação com console de recuperação. [Veja os testes no Ubuntu 22.04](https://github.com/PhoenixxZ2023/turboscript/actions/runs/49174162005).

## **INSTALAÇÃO COM WGET OU CURL**

Entre como administrador em uma VPS Ubuntu 22.04 com Python 3 e `sha256sum`. Escolha **um** dos comandos abaixo. A instalação verifica o SHA-256 antes de executar o arquivo e não ativa serviços de rede. Se já existir um comando `menu`, ele será preservado.

### **WGET**

```bash
(
  set -e
  arquivo=$(mktemp)
  trap 'rm -f -- "$arquivo"' EXIT
  wget -qO "$arquivo" https://raw.githubusercontent.com/PhoenixxZ2023/turboscript/b198d445177fa5f57db0d8248cbd00c612decf8b/turboscript.py
  printf '%s  %s\n' 'f81c4a7ff65f5fbe9df493516f6ab6af9796060e23d81563d1eefbf7f1b2c3c9' "$arquivo" | sha256sum -c -
  /usr/bin/python3 -I -B "$arquivo" --instalar
)
```

### **CURL**

```bash
(
  set -e
  arquivo=$(mktemp)
  trap 'rm -f -- "$arquivo"' EXIT
  curl -fsSL -o "$arquivo" https://raw.githubusercontent.com/PhoenixxZ2023/turboscript/b198d445177fa5f57db0d8248cbd00c612decf8b/turboscript.py
  printf '%s  %s\n' 'f81c4a7ff65f5fbe9df493516f6ab6af9796060e23d81563d1eefbf7f1b2c3c9' "$arquivo" | sha256sum -c -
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
| **08** | Ativar ou desativar a inicialização de stunnel4 e sslh pelo systemd. |
| **09** | Consultar o OpenSSH. Instalar stunnel4 e sslh pelo APT do Ubuntu 22.04, iniciar, parar e reiniciar essas duas unidades com confirmação. |
| **10** | Consultar versão, hashes e arquitetura, conferir arquivos locais e restaurar a versão anterior do gestor. |
| **00** | Voltar ou sair. |

## **PRIMEIRA CONTA**

1. Escolha **01 → 01** e informe um nome como `ts_joao`. Apenas nomes com o prefixo `ts_` são aceitos.
2. Escolha o prazo em dias e confirme com **S**. A conta nasce bloqueada e sem shell interativo. O Linux solicita a senha e a confirmação sem exibi-las.
3. Se a definição de senha for interrompida, use **01 → 03** e depois **01 → 07**. Confira o cadastro em **01 → 04**.

A data indica o primeiro dia sem acesso, em UTC. O bloqueio usa a expiração da conta e não encerra sessões abertas. O programa gerencia apenas contas próprias com grupo privado, sem grupos adicionais e com `nologin`. Não cria diretórios pessoais. O acesso SSH depende da política do servidor. Não há alteração automática de SSH, PAM, firewall ou autenticação de root.

## **ATUALIZAÇÃO E REMOÇÃO**

Repita a instalação usando o comando correspondente à nova versão. Quando o arquivo muda, o programa guarda a versão anterior. Para restaurá-la, use **10 → 05**. O gestor fica em `/usr/local/bin/turboscript`. Se desejar remover as contas, faça isso antes de retirar o programa.

## **LIMITES DESTA ENTREGA**

- **Os sete testes automatizados abrangem o gestor, as contas do Linux e a instalação em contêiner.** Não validam uma conexão SSH externa, tráfego de clientes, portas ou o funcionamento completo do systemd numa VPS.
- A instalação pelo APT pode ativar serviços e abrir portas. Revise a configuração e os certificados antes do uso. O programa não configura portas, roteamento ou certificados automaticamente.
- Os [32 binários legados](https://github.com/PhoenixxZ2023/turboscript/releases/tag/binarios-v1) podem ser conferidos em `binarios-v1` no diretório atual com a opção **10 → 03**. HCR, BHTTP, BTUN e os demais módulos legados não estão integrados a este instalador. O SHA-256 confirma integridade, sem certificar a segurança do código.
- **Não execute os arquivos administrativos antigos das pastas PandaScript e SCRIPTS.** Há credenciais expostas em versões legadas, que precisam ser revogadas. Os comandos acima usam somente o novo gestor. O [painel de demonstração anterior](docs/TESTE.md) continua separado.

## **CRÉDITOS**

Projeto baseado no PandaScript de [PandaHL001](https://t.me/PandaHL001) e no trabalho de Henry Chumo (@ChumoGH).
