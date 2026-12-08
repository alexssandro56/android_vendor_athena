# vendor/athena

<p align="center"><img src="art/logo.png" width="160"></p>

Configuração da ROM [ATHENA](https://github.com/alexssandro56/athena_manifest).

| Arquivo | Para quê |
|---|---|
| `config/common.mk` | o que o produto `athena_<device>` herda: apps (Athena Center, OmniStyle; Infinity X e Pentas opcionais) |
| `config/version.mk` | versão e propriedades `ro.athena.*` |
| `config/BoardConfigAthena.mk` | incluído pelo `BoardConfig.mk` do aparelho: sepolicy da ATHENA |
| `sepolicy/` | regras dos serviços que a ATHENA adiciona ao framework (OptimizationManager) |
| `overlay/common/` | padrões do framework (acesso do Athena Center ao Não perturbe) |
| `overlay/AthenaFrameworkOverlay/` | papel de parede padrão (RRO com prioridade acima do `FrameworkOverlayCustom` da ZeroOne) |
| `bootanimation/` | animação de boot "athenaOS onyx" (o gato de `art/boot-cat.png`); o `vendor/lineage` (fork `athena-17`) usa esta no lugar da da ZeroOne |
| `sdk/` | bibliotecas de outros projetos que os apps precisam (`ax_platform_hooks`, da AxionOS) |
| `tools/athena-keys.sh` | cria as chaves próprias (release-keys) em `vendor/lineage-priv/keys` |
| `tools/athena-ota-json.py` | gera o `<device>.json` da OTA a partir do zip compilado |
| `overlay/common/packages/apps/Updater/` | o atualizador busca as builds da ATHENA (`AthenaOs-onyx/Ota`), não as da ZeroOne |
| `overlay/common/packages/{apps,services}/…/values-pt-rBR/` | tradução pt-BR do Pentas, OptimizationEngine, AxQuickLook, OmniStyle e OmniJaws (que vêm sem ela ou incompletos) |
| `tools/generate_athena_art.py` | desenha as animações, o papel de parede e as prévias em `art/` (Pillow) |
| `tools/athena-port.sh` | prepara o branch `athena-17` de um fork do framework e lista os commits da Yasvara e do Infinity X |

Variáveis que o aparelho pode definir antes de herdar `config/common.mk`:

| Variável | Padrão |
|---|---|
| `ATHENA_MAINTAINER` | `unknown` |
| `ATHENA_BUILD_TYPE` | `UNOFFICIAL` |
| `ATHENA_INCLUDE_WEATHER` | vazio (desligado): OmniJaws (clima) |
| `ATHENA_INCLUDE_OPTIMIZER` | vazio (desligado): OptimizationEngine (Lunaris) |
| `ATHENA_INCLUDE_QUICKLOOK` | vazio (desligado): AxQuickLook (Infinity X) |
| `ATHENA_INCLUDE_INFINITY` | vazio (desligado): AxThemeStore, Themes |
| `ATHENA_INCLUDE_LOCKSTYLES` | vazio (desligado): LockStyles (Lunaris), estilos de relógio da tela de bloqueio; precisa do `snippets/athena-lockstyles.xml` no manifest |
| `TARGET_INCLUDE_PENTAS` | vazio (desligado) |

## Visual

A marca é a coruja de Atena dentro da égide (o escudo): dourado `#E2B85C` sobre a noite
`#070916`/`#181F4A`; no tema claro, tinta `#1C2452` sobre marfim `#F6F1E6`. O Monet tira as
cores do sistema do papel de parede, então o tema padrão já sai nesses tons.

| Boot | Papel de parede |
|---|---|
| <img src="art/boot.png" width="200"> | <img src="art/wallpaper.png" width="200"> |

A animação de boot sai de `tools/generate_athena_bootanimation.py` (`python3 tools/generate_athena_bootanimation.py`,
alguns minutos); o papel de parede e o logo, de `tools/generate_athena_art.py`.

## Assinar com chaves próprias

Sem isso a build sai com as chaves de teste públicas do Android (test-keys). Uma vez, na sua máquina:

```bash
vendor/athena/tools/athena-keys.sh "/C=BR/ST=Estado/L=Cidade/O=ATHENA/OU=ATHENA/CN=ATHENA"
```

As chaves ficam em `vendor/lineage-priv/keys` (fora de qualquer repositório). **Guarde uma cópia
segura e nunca publique.** Sem elas não dá para lançar atualizações que instalem por cima das
suas builds; quem tiver elas consegue assinar builds que o seu aparelho aceita. A primeira build
com chaves novas precisa de instalação limpa se o aparelho tinha uma build com test-keys.

## Publicar uma build (OTA)

O atualizador lê `https://raw.githubusercontent.com/AthenaOs-onyx/Ota/athena-17/<device>.json`.

1. Compile: `m athena` (gera `out/target/product/<device>/ATHENA-<versão>.zip`).
2. Suba o zip num lugar público (por exemplo, uma release no GitHub).
3. Gere a entrada: `python3 vendor/athena/tools/athena-ota-json.py <device> <URL do zip> > <device>.json`
4. Faça commit do `<device>.json` no branch `athena-17` do repositório `AthenaOs-onyx/Ota`.
