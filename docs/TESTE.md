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
| 02 | CPU, memória e espaço em disco |
| 03 | Memória usada sem limpeza de cache |
| 06 | Totais de usuários e sessões SSH ativos registrados no systemd-logind, quando disponíveis. Sessões sem registro, como certos túneis SSH, podem ficar de fora. |
| 09 | Arquivos da pré-release para a arquitetura detectada |
| 10 | Verificação do manifesto embutido, sem baixar arquivos ou executar atualizações |
| 01, 04, 07, 08 | Avisos de ações desativadas |

A execução não exige acesso à rede. Nenhuma opção deste diagnóstico instala serviços ou altera a VPS. O script não substitui o comando menu.

A partir do repositório, confira a reprodução do arquivo e a navegação com `python3 -I -B tools/teste_diagnostico.py`. Para gerar outra cópia, execute `python3 -I -B tools/gerar_teste.py > teste-local.py`.
