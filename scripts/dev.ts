// Utilitários multiplataforma usados pelas tarefas do mise.toml.
// Roda com o bun que o próprio mise instala: `bun scripts/dev.ts <comando>`.
// Só usa APIs do node:*, então não depende de shell (sh/cmd/PowerShell).

import { spawnSync } from "node:child_process";
import { appendFileSync, copyFileSync, existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const p = (...parts: string[]) => join(root, ...parts);
const ENV = p(".env");
const ENV_ENC = p(".env.enc");
const ENV_EXAMPLE = p(".env.example");

const SOPS_DOTENV = ["--input-type", "dotenv", "--output-type", "dotenv"];

function run(cmd: string, args: string[], opts: { quiet?: boolean; env?: NodeJS.ProcessEnv } = {}) {
  const r = spawnSync(cmd, args, {
    cwd: root,
    stdio: opts.quiet ? "pipe" : "inherit",
    env: { ...process.env, ...opts.env },
    encoding: "utf8",
  });
  return { ok: r.status === 0, status: r.status ?? 1, error: r.error, stdout: r.stdout ?? "", stderr: r.stderr ?? "" };
}

function die(msg: string): never {
  console.error(msg);
  process.exit(1);
}

// ───────────── .env ⇄ .env.enc (SOPS + age) ─────────────

function decrypt(): boolean {
  // O sops procura a chave em SOPS_AGE_KEY, SOPS_AGE_KEY_FILE ou no caminho padrão
  // (Linux ~/.config/sops/age/keys.txt · macOS ~/Library/Application Support/sops/age/keys.txt
  //  · Windows %AppData%\sops\age\keys.txt).
  const r = run("sops", ["decrypt", ...SOPS_DOTENV, "--output", ENV, ENV_ENC], { quiet: true });
  if (!r.ok) console.error(r.error ? `sops não executou: ${r.error.message}` : r.stderr.trim());
  return r.ok;
}

function envInit() {
  if (existsSync(ENV)) return console.log(".env já existe — nada a fazer.");
  if (existsSync(ENV_ENC) && decrypt()) return console.log(".env criado a partir do .env.enc.");
  copyFileSync(ENV_EXAMPLE, ENV);
  console.log(
    ".env criado a partir do .env.example (valores de desenvolvimento).\n" +
      "Se você tem a chave age do projeto, rode `mise run env:decrypt` para usar os segredos reais.",
  );
}

function envDecrypt() {
  if (!decrypt()) die("Não foi possível descriptografar o .env.enc (chave age ausente ou sem acesso).");
  console.log(".env atualizado a partir do .env.enc.");
}

function envEncrypt() {
  if (!existsSync(ENV)) die(".env não encontrado. Rode `mise run env:init` primeiro.");
  const r = run("sops", ["encrypt", ...SOPS_DOTENV, "--output", ENV_ENC, ENV]);
  if (!r.ok) die("Falha ao criptografar (confira o recipient em .sops.yaml).");
  console.log(".env.enc atualizado — lembre de commitar.");
}

// ───────────── Banco local ─────────────

function dbReset() {
  for (const f of ["db.sqlite3", "db.sqlite3-journal"]) {
    rmSync(p("apps", "api", "src", f), { force: true });
  }
  console.log("SQLite local removido. Rode `mise run db:migrate` para recriar.");
}

// ───────────── Postgres local via mise (perfil pg) ─────────────

const PG_DIR = p(".data", "postgres");
const PG_LOG = p(".data", "postgres.log");

function pgCfg() {
  const e = process.env;
  return {
    host: e.POSTGRES_HOST || "127.0.0.1",
    port: e.POSTGRES_PORT || "5432",
    db: e.POSTGRES_DB || "parfum_moi",
    user: e.POSTGRES_USER || "parfum_moi",
    password: e.POSTGRES_PASSWORD || "parfum_moi",
  };
}

function pgRequire(bin: string) {
  const r = run(bin, ["--version"], { quiet: true });
  if (r.error) die(`${bin} não encontrado. Rode com o perfil pg: \`mise -E pg run ...\``);
}

function pgRunning(): boolean {
  return existsSync(join(PG_DIR, "PG_VERSION")) && run("pg_ctl", ["status", "-D", PG_DIR], { quiet: true }).ok;
}

function pgStart() {
  pgRequire("pg_ctl");
  const c = pgCfg();
  if (!existsSync(join(PG_DIR, "PG_VERSION"))) {
    mkdirSync(dirname(PG_DIR), { recursive: true });
    const pw = join(tmpdir(), `pgpw-${process.pid}`);
    writeFileSync(pw, c.password, { mode: 0o600 });
    try {
      const r = run("initdb", ["-D", PG_DIR, "-U", c.user, `--pwfile=${pw}`, "--auth=scram-sha-256", "--encoding=UTF8", "--no-locale"]);
      if (!r.ok) die("initdb falhou.");
    } finally {
      rmSync(pw, { force: true });
    }
    // Perfil de baixo consumo de RAM (~dezenas de MB) e acessível só pela própria máquina, via TCP.
    appendFileSync(
      join(PG_DIR, "postgresql.conf"),
      [
        "",
        "# --- parfum-moi: dev local, pouca RAM ---",
        "listen_addresses = '127.0.0.1'",
        `port = ${c.port}`,
        "unix_socket_directories = ''",
        "max_connections = 20",
        "shared_buffers = 32MB",
        "effective_cache_size = 128MB",
        "work_mem = 4MB",
        "maintenance_work_mem = 32MB",
        "wal_buffers = 1MB",
        "max_wal_size = 256MB",
        "",
      ].join("\n"),
    );
  }
  if (!pgRunning()) {
    mkdirSync(dirname(PG_LOG), { recursive: true });
    const r = run("pg_ctl", ["start", "-D", PG_DIR, "-w", "-l", PG_LOG]);
    if (!r.ok) {
      const tail = existsSync(PG_LOG) ? readFileSync(PG_LOG, "utf8").split("\n").slice(-8).join("\n") : "";
      die(`Postgres não subiu (porta ${c.port} ocupada?). Log:\n${tail}`);
    }
  }
  const conn = ["-h", c.host, "-p", c.port, "-U", c.user];
  const env = { PGPASSWORD: c.password };
  const has = run("psql", [...conn, "-d", "postgres", "-tAc", `SELECT 1 FROM pg_database WHERE datname='${c.db}'`], { quiet: true, env });
  if (!has.ok) die("Não consegui conectar ao Postgres local (a senha do .env mudou? use `pg:reset`).");
  if (has.stdout.trim() !== "1" && !run("createdb", [...conn, c.db], { env }).ok) die("createdb falhou.");
  console.log("Postgres local pronto.");
}

function pgEnsure() {
  const host = process.env.POSTGRES_HOST;
  if (host !== "127.0.0.1" && host !== "localhost") return; // SQLite, Docker ou banco remoto
  pgStart();
}

function pgStop() {
  if (!pgRunning()) return console.log("Postgres local já está parado.");
  if (!run("pg_ctl", ["stop", "-D", PG_DIR, "-m", "fast", "-w"]).ok) die("Falha ao parar o Postgres.");
}

function pgReset() {
  if (existsSync(PG_DIR) && pgRunning()) pgStop();
  rmSync(PG_DIR, { recursive: true, force: true });
  rmSync(PG_LOG, { force: true });
  console.log("Dados do Postgres local removidos. `pg:start` recria do zero.");
}

// ───────────── Docker Compose (opcional) ─────────────

function compose(args: string[], opts: { quiet?: boolean } = {}) {
  // O compose usa ${UID}/${GID} para rodar os containers com o seu usuário (bind mounts
  // sem arquivos de root). No Windows não há getuid; vale o padrão 1000 do compose.
  const uid = process.getuid?.();
  const gid = process.getgid?.();
  const env: NodeJS.ProcessEnv = {};
  if (uid !== undefined) env.UID = String(uid);
  if (gid !== undefined) env.GID = String(gid);
  const r = run("docker", ["compose", ...args], { env, ...opts });
  if (r.error) die("Docker não encontrado. Ele é opcional: `mise run dev` roda tudo sem Docker.");
  return r;
}

function composeUp() {
  const owner = `${process.getuid?.() ?? 1000}:${process.getgid?.() ?? 1000}`;
  // Volumes nomeados nascem como root; ajusta o dono para o usuário não-root dos containers.
  const fix = (service: string, dirs: string[]) =>
    compose([
      "run", "--rm", "--no-deps", "--user", "root", service,
      "sh", "-c", `mkdir -p ${dirs.join(" ")} && chown -R ${owner} ${dirs.join(" ")}`,
    ]);
  if (!fix("backend", ["/app/.venv", "/tmp/uv-cache"]).ok) die("Falha ao preparar o volume do backend.");
  if (!fix("frontend", ["/app/node_modules"]).ok) die("Falha ao preparar o volume do frontend.");
  if (!compose(["up", "-d"]).ok) die("docker compose up falhou.");
  console.log("API: http://localhost:8000  |  Frontend: http://localhost:8080");
}

// ───────────── CLI ─────────────

const [cmd, ...rest] = process.argv.slice(2);
switch (cmd) {
  case "env-init": envInit(); break;
  case "env-decrypt": envDecrypt(); break;
  case "env-encrypt": envEncrypt(); break;
  case "db-reset": dbReset(); break;
  case "pg-start": pgStart(); break;
  case "pg-ensure": pgEnsure(); break;
  case "pg-stop": pgStop(); break;
  case "pg-reset": pgReset(); break;
  case "pg-status": console.log(pgRunning() ? "rodando" : "parado"); break;
  case "pg-psql": {
    const c = pgCfg();
    process.exit(run("psql", ["-h", c.host, "-p", c.port, "-U", c.user, "-d", c.db], { env: { PGPASSWORD: c.password } }).status);
  }
  case "compose-up": composeUp(); break;
  case "compose": process.exit(compose(rest).status); break;
  default:
    die("Uso: bun scripts/dev.ts <env-init|env-decrypt|env-encrypt|db-reset|pg-start|pg-ensure|pg-stop|pg-status|pg-psql|pg-reset|compose-up|compose ...>");
}
