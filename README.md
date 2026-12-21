# parfum-moi

Hub de P&D e formulação de perfumaria. Monorepo:

- `apps/api` — Django + DRF (Python gerenciado pelo uv)
- `apps/web` — Vue 3 + Vite (Bun)

## Sobre o projeto

Projeto de estudo: aprender **Django + Django REST Framework** construindo um sistema
com regra de negócio de verdade (matérias-primas, fórmulas e lotes de perfumaria) e,
depois, relembrar **Vue 3** no front. Outro foco de aprendizado é o **ambiente
one-setup**: subir tudo com um comando, usando o [mise](https://mise.jdx.dev) — mas
sem obrigar ninguém a ele: quem clonar pode usar os atalhos do **Make** ou o
**Docker Compose**, como explicado em "Três formas de rodar" abaixo.

A especificação do sistema está em [`system-espec.md`](system-espec.md).

## Início rápido (um comando só, qualquer SO)

O [mise](https://mise.jdx.dev) instala e fixa **tudo** que o projeto usa (uv, Python, bun, node, sops, age)
no seu usuário, sem tocar no sistema. Não precisa de Docker, Make, Python ou Node instalados.

```sh
# 1. Tenha o mise (uma vez por máquina). Escolha um:
curl https://mise.run | sh        # Linux / macOS
winget install jdx.mise           # Windows
brew install mise                 # macOS (Homebrew)
# ...ou, sem instalar nada: ./bin/mise (Linux/macOS) · bin\mise.cmd (Windows) — veja "Bootstrap" abaixo

# 2. Confie na config do projeto e rode
mise trust
mise run setup     # .env, dependências, migrações
mise run dev       # API em :8000 + Web em :8080
```

`mise tasks` lista tudo. As principais:

| Tarefa | O que faz |
| --- | --- |
| `mise run setup` | Instala ferramentas, cria `.env`, instala deps, migra o banco, configura roles e roda o seed (só na primeira vez) |
| `mise run dev` | API + Web juntos (SQLite, sem Docker) |
| `mise run api:manage -- createsuperuser` | Qualquer comando do `manage.py` |
| `mise run db:roles` | Cria grupos e permissões |
| `mise run db:bootstrap` | Roles + seed da primeira utilização (seed só se o banco estiver vazio; `--force` repopula) |
| `mise run db:reset` | Apaga o SQLite local |
| `mise run api:uv -- add <pacote>` / `mise run web:bun -- add <pacote>` | Gerenciar dependências |
| `mise run test` · `mise run lint` · `mise run web:build` | Qualidade |

Portas: `API_HOST_PORT` (8000) e `WEB_HOST_PORT` (8080), no `.env` ou no ambiente.

## Três formas de rodar (escolha a sua)

O mise é a fonte da verdade das tarefas, mas ninguém é obrigado a usá-lo:

| Forma | Comando | O que você precisa ter instalado |
| --- | --- | --- |
| **mise** (recomendada) | `mise run setup && mise run dev` | Só o mise — ele instala o resto (uv, Python, bun, node, sops, age) |
| **Make** | `make setup && make dev` | `make` + mise (ou o lançador `bin/mise` do repo): os alvos só delegam às tarefas do mise |
| **Docker Compose** | `docker compose up` | Só o Docker: sobe Postgres 17 + API + Web em containers, sem mise |

No Docker Compose, crie antes um `.env` a partir do `.env.example` (o compose lê
`POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` e as portas dele). Com o mise,
`mise run docker:up` faz o mesmo já criando o `.env` para você.

## Customização

- **Portas:** `API_HOST_PORT` (8000), `WEB_HOST_PORT` (8080) e `POSTGRES_PORT` (5432),
  no `.env` ou no ambiente — valem para mise, Make e Docker Compose.
- **Banco:** SQLite por padrão, sem instalar nada. Para Postgres local sem Docker,
  use o perfil `pg` (abaixo); para sempre usar o perfil, crie `.miserc.toml` com
  `env = ["pg"]`.
- **Segredos:** o `.env` é seu e fica fora do git. O SOPS + age (`.env.enc`) é
  opcional — um exercício de compartilhamento seguro de segredos; sem a chave age,
  o setup usa o `.env.example` com valores de desenvolvimento e o projeto roda igual.
- **Versões das ferramentas:** fixadas no `mise.toml` e travadas no `mise.lock`
  (rode `mise lock` e commite para atualizar).
- **Tarefas:** `mise tasks` lista tudo; qualquer comando do Django roda com
  `mise run api:manage -- <comando>` (ou `make manage <comando>`).

## Segredos (.env) — SOPS + age (opcional)

O SOPS + age aqui é mais um exercício de preocupação com segurança e compartilhamento
de segredos do que uma necessidade: **sem chave age nenhuma, o projeto roda igual** —
o `mise run env:init` simplesmente cria o `.env` a partir do `.env.example`, com
valores de desenvolvimento.

Para quem tem a chave: `.env.enc` é o `.env` criptografado com SOPS + age e vai para
o git. `mise run env:init` descriptografa o `.env.enc` se você tiver a chave age
(`SOPS_AGE_KEY`, `SOPS_AGE_KEY_FILE` ou o caminho padrão do sops).

- `mise run env:decrypt` — força `.env.enc` → `.env`
- `mise run env:encrypt` — `.env` → `.env.enc` (depois commite)
- Dar acesso a outra pessoa: adicione a chave pública dela em `.sops.yaml` e rode `sops updatekeys .env.enc`

## Postgres local sem Docker (perfil `pg`)

Para desenvolver contra um Postgres de verdade (pouca RAM, sem Docker/VM), use o perfil `pg`. O mise instala o
Postgres 17 (conda-forge, com os módulos contrib: `pg_trgm`, `unaccent`, `citext`, `hstore`, `pgcrypto`...) e o
sobe com configuração enxuta (`shared_buffers=32MB`, `max_connections=20`), só em `127.0.0.1`.

```sh
mise -E pg run setup      # instala o Postgres, cria o cluster em .data/postgres e o banco, migra
mise -E pg run dev        # sobe o Postgres automaticamente e depois API + Web
mise -E pg run pg:psql    # console SQL
mise -E pg run pg:stop    # para o Postgres (ele continua rodando após o dev)
mise -E pg run pg:reset   # apaga os dados locais
```

Usuário, senha e banco vêm do `.env` (`POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`, `POSTGRES_PORT`); se mudar
a senha depois de criado o cluster, rode `pg:reset`. Para usar o perfil sempre, crie `.miserc.toml` com `env = ["pg"]`.
Extensões que não são do contrib (PostGIS, pgvector) não vêm nesse pacote.

## Docker (opcional)

Único item que o mise não instala. Com Docker presente, sobe Postgres 17 + API + Web em containers:

```sh
mise run docker:up      # ou: make up, ou direto: docker compose up
mise run docker:logs
mise run docker:down
```

## Make (opcional)

O `Makefile` só delega ao mise (`make setup`, `make dev`, `make up`, `make manage createsuperuser`...).
Ele usa o lançador `bin/mise` do repo se existir; senão, o `mise` do seu PATH.

## Bootstrap sem instalar o mise

O repo já traz o lançador do mise em `bin/` (baixa a versão fixada na primeira
execução). Para rodar sem instalar nada antes:

```sh
./bin/mise trust
./bin/mise run setup
./bin/mise run dev
# Windows: bin\mise.cmd trust / bin\mise.cmd run setup / bin\mise.cmd run dev
```

Reprodutibilidade: as versões exatas das ferramentas ficam travadas no `mise.lock`
(atualize com `mise lock` e commite).
