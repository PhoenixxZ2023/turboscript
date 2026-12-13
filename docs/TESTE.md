# TurboScript • Teste isolado do menu original

**Use uma conta comum em Linux com Python 3.** O arquivo original de menu permanece em espanhol com a mesma numeração. Em vez de carregar os módulos administrativos, a prévia verifica o SHA-256 do arquivo e interpreta só as linhas de apresentação. A memória, a CPU e os indicadores da tela são simulados.

Na raiz desta revisão, execute

```bash
python3 -I tools/menu.py
python3 -I tools/teste_previa.py
```

A segunda chamada verifica a prévia, as três consultas de memória e a interrupção dos cinco pontos de instalação ou atualização. O diagnóstico de memória consulta o Linux local em modo de leitura. O teste não instala serviços.

## Escopo da proposta de contenção

- Preservar o menu principal. Não execute o arquivo administrativo original. As linhas 113, 115, 712 e 914 da versão analisada ainda podem remover logs, alterar o PAM ou apagar arquivos temporários.
- Substituir a limpeza de memória destrutiva por uma leitura de MemAvailable. As rotinas passam a imprimir a memória disponível sem limpar logs, matar processos ou modificar a swap.
- Suspender os instaladores antigos e o atualizador até que as rotinas administrativas estejam prontas. Isso interrompe o fluxo de instalação antigo, inclusive os links do README original.
- Retirar da árvore atual os executáveis avulsos e pacotes migrados para a [pré-release](https://github.com/PhoenixxZ2023/turboscript/releases/tag/binarios-v1), além dos arquivos token.sh e da cópia adm-lite.tar.gz. Os arquivos antigos continuam no histórico. Com todos os anexos da pré-release numa pasta separada, use o SHA256SUMS desta revisão para conferir os 32 arquivos.

**Atenção** — A proposta no GitHub não remove as credenciais embutidas nos scripts legados menu_inst e usercodes. Revogue os tokens no BotFather. O histórico público contém versões anteriores. As alterações adicionais nesses módulos existem apenas no pacote de revisão local. Nenhuma dessas versões foi homologada em produção.

## Painel interativo em português

O arquivo independente [TurboScript-teste.py](../TurboScript-teste.py) mostra a apresentação do menu em português. Foi gerado a partir do menu original com o hash conferido. É possível usá-lo sozinho, fora da árvore do projeto. O script requer Linux e Python 3 e pode rodar com uma conta comum.

```bash
python3 -I -B TurboScript-teste.py
```

Para imprimir uma tela sem navegar, acrescente `--resumo`. Digite 0 ou 00 para sair. Os dados vêm das estatísticas do Linux, que podem refletir o sistema hospedeiro em ambientes com contêineres. Um ponto de interrogação indica que o estado não foi medido.

| Opção | Resultado do teste |
|---|---|
| 01 | Criar, editar, renovar, bloquear e excluir cadastros fictícios. Não digite dados pessoais. O programa não pede senhas. |
| 02 | Dados reais da VPS na opção 06. A opção 04 consulta o controle de congestionamento TCP. |
| 03 | Memória em uso, sem limpeza de cache |
| 04 e 08 | Desinstalação e início automático desativados |
| 06 | Contagem de sessões SSH registradas no systemd-logind, quando disponível. Pode excluir túneis sem sessão registrada. |
| 07 | Consulta de swap, tráfego acumulado, fuso horário, configuração TCP e recursos da VPS |
| 09 | Simulação dos estados de protocolos em memória. Os itens 20, 23 e 26 abrem ferramentas ou consultas. |
| 10 | Conferência do manifesto, catálogo da arquitetura e verificação de arquivos locais por SHA-256 |

**As alterações simuladas são descartadas ao sair.** Use 00 para voltar e P ou A para trocar de página quando o menu exceder a altura do terminal. Para testar, entre em 01, escolha 01, crie uma conta fictícia, pressione Enter para usar 30 dias e depois confira a lista em 04.

Para verificar downloads, coloque os executáveis da [pré-release](https://github.com/PhoenixxZ2023/turboscript/releases/tag/binarios-v1) em uma pasta chamada `binarios-v1` no diretório em que iniciar o programa. Selecione 10 e depois 03. O programa lê os arquivos, verifica os hashes e informa os ausentes ou divergentes sem executá-los. Nomes técnicos e nomes digitados preservam maiúsculas e minúsculas.

A execução não exige acesso à rede. Nenhuma opção deste diagnóstico instala serviços ou altera a VPS. O script não substitui o comando menu.

A partir do repositório, confira a reprodução do arquivo e a navegação com `python3 -I -B tools/teste_diagnostico.py`. Para gerar outra cópia, execute `python3 -I -B tools/gerar_teste.py > teste-local.py`.
