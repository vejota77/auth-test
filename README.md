# Auth Demo

Aplicação de autenticação construída com Flask. O projeto demonstra um fluxo completo de cadastro, login e logout, com senhas armazenadas como hash e páginas protegidas por sessão.

## Destaques

- Application factory e blueprints para separar responsabilidades.
- SQLite com Flask-SQLAlchemy; `DATABASE_URL` permite trocar o banco por ambiente.
- Senhas com `werkzeug.security`; nenhum segredo é versionado.
- Testes automatizados com pytest e execução no GitHub Actions.
- Interface responsiva em português.

## Como executar

```bash
git clone https://github.com/vejota77/auth-test.git
cd auth-test
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
export SECRET_KEY="troque-esta-chave-em-producao"
python app.py
```

Abra `http://127.0.0.1:5000`, crie uma conta e entre. Para desenvolvimento, use `pip install -r requirements-dev.txt` e rode `pytest`.

## Segurança e limites

Este é um projeto de portfólio, não uma solução pronta para produção. Antes de publicar uma aplicação real, inclua CSRF, rate limiting, confirmação de e-mail, recuperação de senha, logging estruturado e migrations com Alembic/Flask-Migrate.

## Estrutura

```text
app/             # factory, rotas, modelos e extensões
templates/       # interface Jinja
tests/           # testes de autenticação
.github/         # integração contínua
```
