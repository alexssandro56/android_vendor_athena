# vendor/athena

Configuração da ROM [ATHENA](https://github.com/alexssandro56/athena_manifest).

| Arquivo | Para quê |
|---|---|
| `config/common.mk` | o que o produto `athena_<device>` herda: apps (Athena Center, OmniStyle; Infinity X e Pentas opcionais) |
| `config/version.mk` | versão e propriedades `ro.athena.*` |
| `overlay/common/` | padrões do framework (acesso do Athena Center ao Não perturbe) |
| `tools/athena-port.sh` | prepara o branch `athena-17` de um fork do framework e lista os commits da Yasvara e do Infinity X |

Variáveis que o aparelho pode definir antes de herdar `config/common.mk`:

| Variável | Padrão |
|---|---|
| `ATHENA_MAINTAINER` | `unknown` |
| `ATHENA_BUILD_TYPE` | `UNOFFICIAL` |
| `ATHENA_INCLUDE_INFINITY` | vazio (desligado): OmniJaws, AxQuickLook, AxThemeStore, Themes |
| `TARGET_INCLUDE_PENTAS` | vazio (desligado) |
