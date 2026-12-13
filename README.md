# TurboScript • Gerenciador de VPS

**EM AUDITORIA • NÃO INSTALAR EM PRODUÇÃO**

Projeto derivado do PandaScript de PandaHL001 e do trabalho de Henry Chumo (@ChumoGH). O menu principal permanece original. Os scripts desta branch ainda são os legados.

[Auditoria de segurança](docs/AUDITORIA.md) · [Inventário](docs/inventario.json) · [Catálogo SHA-256](binarios.json) · [Pré-releases](https://github.com/PhoenixxZ2023/turboscript/releases)

A auditoria identificou credenciais expostas, downloads sem validação e alterações que podem comprometer o acesso à VPS. Revogue os tokens afetados. Não compartilhe chaves privadas nem instale sobre uma máquina com TurboGH.

## Verificação dos binários

O catálogo relaciona 32 executáveis a suas arquiteturas, caminhos originais e resumos SHA-256. Para conferir os anexos da versão `binarios-v1` na mesma pasta, use `sha256sum --strict -c SHA256SUMS`. Compare os valores com o catálogo de uma revisão confiável. A integridade dos bytes não certifica a segurança dos executáveis.
