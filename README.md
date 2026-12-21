# parfum-moi

Hub de P&D e formulação de perfumaria. Monorepo:

- `apps/api` — Django + DRF (Python gerenciado pelo uv)
- `apps/web` — Vue 3 + Vite (Bun)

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
| `mise run setup` | Instala ferramentas, cria `.env`, instala deps, migra o banco |
| `mise run dev` | API + Web juntos (SQLite, sem Docker) |
| `mise run api:manage -- createsuperuser` | Qualquer comando do `manage.py` |
| `mise run db:roles` | Cria grupos e permissões |
| `mise run db:reset` | Apaga o SQLite local |
| `mise run api:uv -- add <pacote>` / `mise run web:bun -- add <pacote>` | Gerenciar dependências |
| `mise run test` · `mise run lint` · `mise run web:build` | Qualidade |

Portas: `API_HOST_PORT` (8000) e `WEB_HOST_PORT` (8080), no `.env` ou no ambiente.

## Segredos (.env)

`.env.enc` é o `.env` criptografado com SOPS + age e vai para o git. `mise run env:init` cria o `.env`:
descriptografa o `.env.enc` se você tiver a chave age (`SOPS_AGE_KEY`, `SOPS_AGE_KEY_FILE` ou o caminho padrão
do sops); senão usa o `.env.example` com valores de desenvolvimento.

- `mise run env:decrypt` — força `.env.enc` → `.env`
- `mise run env:encrypt` — `.env` → `.env.enc` (depois commite)
- Dar acesso a outra pessoa: adicione a chave pública dela em `.sops.yaml` e rode `sops updatekeys .env.enc`

## Docker (opcional)

Único item que o mise não instala. Com Docker presente, sobe Postgres 17 + API + Web em containers:

```sh
mise run docker:up      # ou: make up
mise run docker:logs
mise run docker:down
```

## Make (opcional)

O `Makefile` só delega ao mise (`make setup`, `make dev`, `make up`, `make manage createsuperuser`...).

## Bootstrap sem instalar o mise

Para quem clona e quer rodar sem instalar nada antes, gere uma vez e commite o lançador (baixa o mise fixado na versão):

```sh
mise generate install-script -w --windows   # cria bin/mise e bin/mise.cmd
git add bin && git commit -m "chore: bootstrap do mise"
# depois: ./bin/mise run setup   (Windows: bin\mise.cmd run setup)
```

Reprodutibilidade: rode `mise lock` e commite o `mise.lock` para travar as versões exatas das ferramentas.
