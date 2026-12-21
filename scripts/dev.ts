// Utilitários multiplataforma usados pelas tarefas do mise.toml.
// Roda com o bun que o próprio mise instala: `bun scripts/dev.ts <comando>`.
// Só usa APIs do node:*, então não depende de shell (sh/cmd/PowerShell).

import { spawnSync } from "node:child_process";
import { copyFileSync, existsSync, rmSync } from "node:fs";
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
  return { ok: r.status === 0, status: r.status ?? 1, error: r.error, stderr: r.stderr ?? "" };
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
  case "compose-up": composeUp(); break;
  case "compose": process.exit(compose(rest).status); break;
  default:
    die("Uso: bun scripts/dev.ts <env-init|env-decrypt|env-encrypt|db-reset|compose-up|compose ...>");
}
