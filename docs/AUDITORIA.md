# TurboScript • Auditoria estática de 13/12/2026

> **Escopo** — Esta branch contém somente documentação e catálogo. As correções descritas abaixo foram feitas e testadas em uma cópia local separada. Os scripts da branch e da main ainda contêm os problemas relatados. Não execute os instaladores.

**Recomendação — não instalar em produção.** Os números de linha referem-se à revisão original `ac92c1fa327f0199efaf223eb15aff0b92c94c3d`. O [inventário](inventario.json) cobre os 138 arquivos rastreados, com tamanho, hash, classificação e linhas sinalizadas por padrões. Um padrão pode corresponder a comentários, código inativo ou chamadas legítimas. O inventário não comprova que todos os caminhos sejam executáveis.

## Prioridades

| Risco | Evidência na base original | Correção ou ação pendente |
|---|---|---|
| Crítico | Credenciais de bot em `PandaScript/Otros/token.sh` e `SCRIPTS/token.sh` na linha 1, `PandaScript/menu_inst` na 14 e `PandaScript/adm-lite/usercodes` na 18. Cópia em `PandaScript/adm-lite.tar.gz`. | Retiradas da revisão, inclusive a cópia compactada. O titular precisa revogar os tokens no BotFather, conferir o uso e cadastrar substitutos fora do Git. O histórico continua público. |
| Crítico | `PandaScript/setup` 19–20, 67 e 127 e seguintes carrega conteúdo remoto e substitui a política de senhas do PAM. `PandaScript/menu_inst` 522, 552 e 3699 contém mudanças de acesso root via SSH. | Entrada do instalador suspensa. Retirar a reconfiguração global, verificar cada dependência e testar recuperação com console independente antes de reativar. |
| Alto | `PandaScript/adm-lite/usercodes` 5–11 usa senha em argumentos e código Python. A linha 2462 prevê senha padrão no desbloqueio. | A função usa entrada padrão e rejeita quebra de linha. Removida a senha fixa desse caminho. Revisar separadamente as contas geradas por HWID, os demais usos de OpenSSL e a persistência de credenciais. |
| Alto | `PandaScript/adm-lite/menu` 100, 134 e outras carregam código remoto. Na linha 914 há exclusão global em /tmp. O bloco de saída encerra processos por nome. | Arquivo preservado por solicitação. Teste restrito à apresentação. Antes do uso real, limitar limpeza a diretórios próprios e controlar processos pela unidade do serviço. A função inicial chekKEY retorna na linha 3, portanto não foi contado como envio ativo o código que vem logo após esse retorno. |
| Alto | `PandaScript/adm-lite/cabecalho` 539 e 633 concede escrita ampla. `PandaScript/Otros/install_udp.sh` 401 e 418 e `PandaScript/Otros/udpmod` 313 contêm ações globais de firewall. | Retirado o modo 777 dos dois pontos no cabeçalho. Isolar regras por serviço e validar o diretório de trabalho e os proprietários antes de usar os módulos. |
| Alto | `SCRIPTS/certificadossl.sh` 262–281 previa envio de IP, domínio e chave para Telegram. Há dependências externas sem validação e um script ofuscado em `SCRIPTS/x-ui.sh`. | Removido esse envio e as chamadas com os tokens embutidos em dois módulos. Manter os demais scripts sem execução até verificar origem, finalidade e dados transmitidos. |
| Alto | O ZIP de BTUN inclui fontes, instalador e executáveis. O histórico mantém os conteúdos anteriores. | Distribuir somente os 12 ELF selecionados do ZIP. Confirmar direitos de redistribuição de cada componente e avaliar a exposição dos fontes. A remoção da árvore atual não apaga clones nem versões anteriores. |
| Crítico | `SCRIPTS/zerossl.sh` 217 orientava a compartilhar um ZIP que inclui a chave privada nas linhas 230 e 289. | Importação por link suspensa. Se esse ZIP já foi publicado, revogar o certificado afetado e gerar outro com nova chave mantida no servidor. |
| Operacional | `PandaScript/Otros/root-pass.sh` 2 contém conflito de mesclagem e `PandaScript/Otros/colores` 192 contém instrução inválida no case. | Corrigidos. Alteração de senha root reduzida ao passwd local, sem habilitar login SSH. |
| Operacional | Falham na análise com Python 3 os arquivos `PandaScript/Otros/autoconfig-sh/PDirect.py` e `PandaScript/adm-lite/{PDirect,PGet,POpen,PPub}.py`. | Migração pendente. Não instalar Python 2 para contornar o problema. |

## Cobertura e limites

A base contém 68 arquivos classificados como Shell, 6 Python, 19 ELF avulsos, 4 pacotes e 41 outros textos. A análise inicial marcou 13 arquivos com possíveis exceções de TLS, 23 com execução remota e 6 com limpeza ampla. As categorias se sobrepõem. O catálogo inclui ainda 12 executáveis do BTUN e o v2ctl. O pacote de fontes do stunnel permanece no projeto. Não houve execução de binários, desofuscação integral, teste de intrusão, validação de tráfego ou instalação em uma VPS.

Os 32 hashes pertencem aos arquivos recebidos. Não houve compilação reproduzível nem assinatura digital. O fluxo de publicação compara os arquivos baixados com os hashes calculados antes do envio. Na revisão local a conferência é feita sobre os arquivos preparados.

A prévia usa o trecho de apresentação original com indicadores simulados. A tradução abrange documentação, página e parte das mensagens e submenus. Permanecem mensagens em espanhol, comandos de terceiros e referências de download legadas, inclusive no menu original. O catálogo é uma via de obtenção para análise. A integração de todos os módulos com ele e os testes funcionais ainda estão pendentes.

## Antes da homologação

1. Revogar credenciais, revisar o histórico com o proprietário e conferir os direitos dos componentes.
2. Separar diretórios e comandos de outras instalações. O projeto usa /etc/adm-lite, /etc/ADMcgh e /bin/menu, que podem colidir com o TurboGH.
3. Eliminar downloads sem verificação, escritas globais no PAM e mudanças de SSH e firewall sem restauração. Conferir também tarefas agendadas e rotinas de desinstalação.
4. Em VPS descartável, com snapshot e console de recuperação, comparar configurações, serviços, contas e portas antes e depois de cada ação. Testar atualização, interrupção e reversão antes do uso real.
