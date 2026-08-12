# auth-test

Projeto Python de cybersecurity aplicada: autenticação, **controle de
escalação de privilégio (RBAC)** e **criptografia de dados em repouso**,
construído sobre Flask + SQLAlchemy.

## O que este projeto demonstra

- **Autenticação**: senha nunca armazenada em texto claro — só hash scrypt.
  A política aceita 12–72 caracteres, portanto é compatível com uma futura
  migração para bcrypt sem truncamento silencioso. A sessão guarda só o `id`
  e expira após oito horas.
- **Autorização / least privilege**: rota `/admin` só é acessível a contas
  com `role = admin`. O papel é **sempre lido do banco a cada requisição**
  (`app.py`, `before_request` → `g.user`), nunca de sessão, cookie ou campo
  de formulário — é assim que se evita escalação de privilégio. Ver
  `decorators.py` e o teste em `tests/test_privilege_escalation.py`
  (inclui um teste que tenta forjar `role` na sessão e confirma que isso
  não tem efeito nenhum).
- **Criptografia simétrica (dado em repouso)**: a feature "meus segredos"
  cifra o texto do usuário com Fernet (`cryptography`, AES-128 em modo CBC +
  HMAC) antes de gravar no banco. A chave vem só de variável de ambiente.

### Hash vs. criptografia — a pergunta clássica de entrevista

- **Hash** (senha, `password_hash`): função **unidirecional**. Dado o hash,
  não existe forma de recuperar a senha original — só comparar um novo hash
  com o salvo (`check_password_hash`). Serve pra provar "essa é a senha
  certa", nunca pra recuperar o valor.
- **Criptografia** (segredos do usuário, `ciphertext`): **reversível**, por
  design — o usuário precisa reaver o texto original. Isso exige guardar
  (fora do banco) uma chave capaz de decifrar. Se a chave vazasse, todo dado
  cifrado com ela vazaria também — por isso ela vive só em variável de
  ambiente, nunca no banco, nunca no git.

## Como rodar

### Opção 1 — Docker Compose (app + Postgres, self-contido)

```bash
cp .env.example .env
# edite .env: gere SECRET_KEY, SECRET_ENCRYPTION_KEY e uma senha de Postgres
docker compose up
```

App em `http://localhost:5000`.

> **Limitação conhecida:** este `docker-compose.yml` foi escrito mas **não
> foi validado ponta a ponta** no ambiente em que este repositório foi
> reconstruído (sandbox sem acesso a um daemon Docker aninhado). Rode
> `docker compose up` localmente antes de confiar nele para a demonstração.

### Opção 2 — dev local com SQLite (sem Docker)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt

export SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")
export SECRET_ENCRYPTION_KEY=$(python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())")
# sem DATABASE_URL -> usa sqlite:///instance/auth.db automaticamente

python app.py
```

### Promover um usuário a admin

Sem rota HTTP pública para isso (de propósito — promoção de admin não é
self-service). Uso local, via CLI do Flask:

```bash
flask --app app promote-admin <username>
```

### Testes

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

O gate local e da CI é:

```bash
ruff check .
python -m compileall -q app.py blueprints cli.py config.py crypto_utils.py decorators.py extensions.py models.py security.py
pytest
git diff --check
```

Cobertura mínima é 90%; o baseline medido no fechamento do MVP foi 95%.
Cobertura: registro, login (sucesso/falha), **bloqueio de escalação de
privilégio** (`tests/test_privilege_escalation.py` — o teste mais
importante do repo), e round-trip de criptografia dos segredos.

## Controles de segurança

- cookie de sessão `HttpOnly`, `SameSite=Lax`, `Secure` em produção e sem
  renovação implícita de prazo;
- `SECRET_KEY` obrigatória em todos os ambientes e com pelo menos 32
  caracteres em produção; debug recusado em produção;
- CSRF obrigatório em todos os formulários mutáveis; logout é somente POST;
- limite de login por IP **e** conta, com expiração/limpeza de estado. É
  deliberadamente por processo: uma implantação multi-worker deve usar store
  compartilhado antes de escalar;
- falha de login uniforme e custo dummy quando a conta não existe, reduzindo
  enumeração temporal;
- CSP, `X-Frame-Options: DENY`, `nosniff`, `Referrer-Policy` e `no-store`;
- não existe conta admin automática; promoção ocorre exclusivamente via CLI
  local. Consultas seguem SQLAlchemy parametrizado e SQLite usa caminho
  absoluto estável em `instance/`.

## Estrutura

```
app.py                      application factory create_app() + entrypoint
config.py                   leitura de env vars, sem nenhum default secreto
extensions.py                instância compartilhada do SQLAlchemy
models.py                   User (com role) e Secret (ciphertext)
decorators.py                login_required / admin_required
crypto_utils.py              Fernet: encrypt_text / decrypt_text
cli.py                       comando `flask promote-admin`
blueprints/
  auth.py                    /register, /login, /logout
  main.py                    / (dashboard do usuário autenticado)
  admin.py                   /admin (RBAC)
  secrets_bp.py               /secrets (segredos cifrados)
templates/                   UI (login, registro, home, admin, segredos, 403)
tests/                       pytest — auth, RBAC, criptografia
docker-compose.yml            app + Postgres 16 com healthcheck
Dockerfile
```

Arquitetura: **application factory** (`create_app()`, sem estado global de
app) + **Blueprints** — cada área de responsabilidade (auth, dashboard,
admin, segredos) é um módulo isolado registrado em `app.py`. `flask --app
app promote-admin` funciona porque o Flask CLI detecta `create_app()`
automaticamente, sem precisar expor uma variável `app` global.

## Limitações conhecidas

- **Histórico de git**: versões anteriores deste repositório tinham
  `SECRET_KEY` cravada no código-fonte (`app.py`). O valor foi removido do
  código atual, mas **continua presente no histórico de commits** (git
  guarda tudo, não só o estado atual). Reescrever o histórico
  (`git filter-repo` + force-push) removeria isso definitivamente, mas é
  uma operação destrutiva e irreversível sobre um repositório remoto — não
  foi feita sem aprovação explícita do dono do repositório. Enquanto isso
  não acontecer, trate qualquer `SECRET_KEY` antiga do histórico como
  comprometida (nunca reaproveite o valor).
- **`docker-compose.yml` não testado ponta a ponta** no ambiente em que foi
  escrito (ver acima) — a lógica da aplicação foi validada via SQLite e
  `Flask.test_client()`, não via Postgres real.
- Servidor de desenvolvimento do Flask (`app.run`) não é adequado para
  produção — para isso, um WSGI server (gunicorn/uwsgi) atrás de um proxy.
- O rate limiter em memória não é distribuído; antes de múltiplos processos,
  configurar backend compartilhado (por exemplo Redis) e proxy confiável para
  identificação de IP.
