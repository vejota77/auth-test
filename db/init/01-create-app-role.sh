#!/usr/bin/env bash
# Cria o papel de aplicação com privilégio mínimo no Postgres do auth-test.
#
# Mecanismo: qualquer arquivo .sh executável colocado em
# /docker-entrypoint-initdb.d/ é rodado automaticamente pela imagem oficial
# postgres:16 na PRIMEIRA inicialização do volume de dados (diretório de
# dados vazio) -- documentado em https://hub.docker.com/_/postgres, seção
# "Initialization scripts". Em `docker-compose.yml`, este diretório é
# montado em /docker-entrypoint-initdb.d/ (somente leitura).
#
# Por que .sh e não .sql puro: scripts .sql rodados pelo entrypoint não têm
# acesso a variáveis de ambiente para interpolação -- um .sh pode usar o
# shell para injetar a senha do papel a partir de env var, evitando
# hardcode de segredo no arquivo versionado (mesma convenção já usada em
# config.py/.env.example para SECRET_KEY/SECRET_ENCRYPTION_KEY).
#
# Motivação (ver mega-brain/04-projetos/atlas/plano-hardening-auth-test.md,
# seção "4. Proteção do banco de dados"): o usuário POSTGRES_USER ("auth")
# é o superusuário de bootstrap do cluster -- dono efetivo de tudo. A
# aplicação só precisa de SELECT/INSERT/UPDATE/DELETE nas próprias tabelas;
# nunca precisa criar/alterar/apagar schema, nem gerenciar outros papéis.

set -euo pipefail

: "${AUTH_APP_ROLE:?AUTH_APP_ROLE não definida -- ver .env.example}"
: "${AUTH_APP_PASSWORD:?AUTH_APP_PASSWORD não definida -- ver .env.example}"

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
    -- Atributos de papel documentados em
    -- https://www.postgresql.org/docs/16/role-attributes.html: LOGIN para
    -- poder autenticar, e explicitamente SEM nenhum atributo de
    -- privilégio elevado (superusuário, criar banco, criar papel,
    -- replicação, bypass de row-level security).
    CREATE ROLE "${AUTH_APP_ROLE}" WITH
        LOGIN
        PASSWORD '${AUTH_APP_PASSWORD}'
        NOSUPERUSER
        NOCREATEDB
        NOCREATEROLE
        NOREPLICATION
        NOBYPASSRLS;

    -- O papel PUBLIC (todo papel herda dele implicitamente) recebe por
    -- padrão CONNECT no banco e, em versões antigas do Postgres, CREATE no
    -- schema public. Revogar tudo de PUBLIC explicitamente e conceder só
    -- ao papel de aplicação o que ele precisa é o padrão descrito em
    -- https://www.postgresql.org/docs/16/sql-grant.html (seção "Notes").
    REVOKE ALL ON DATABASE "${POSTGRES_DB}" FROM PUBLIC;
    REVOKE ALL ON SCHEMA public FROM PUBLIC;

    -- Privilégio mínimo para a aplicação alcançar suas próprias tabelas:
    -- conectar ao banco e usar (não criar/alterar) o schema public.
    GRANT CONNECT ON DATABASE "${POSTGRES_DB}" TO "${AUTH_APP_ROLE}";
    GRANT USAGE ON SCHEMA public TO "${AUTH_APP_ROLE}";

    -- DML nas tabelas que já existirem no momento desta inicialização
    -- (tipicamente nenhuma -- Flask-SQLAlchemy só roda `db.create_all()`
    -- depois, quando o serviço "web" sobe, usando o papel dono "${POSTGRES_USER}").
    -- Mantido por completude/idempotência para o caso de reset de volume
    -- com schema pré-existente. Nunca inclui CREATE, DROP, ALTER, TRUNCATE,
    -- REFERENCES, TRIGGER nem GRANT OPTION -- ver a lista de privilégios de
    -- tabela em https://www.postgresql.org/docs/16/sql-grant.html.
    GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO "${AUTH_APP_ROLE}";
    GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO "${AUTH_APP_ROLE}";

    -- ALTER DEFAULT PRIVILEGES garante que tabelas/sequências criadas DEPOIS
    -- por "${POSTGRES_USER}" (é exatamente o que `db.create_all()` faz no
    -- primeiro start do serviço "web") já nasçam com o mesmo privilégio
    -- mínimo para o papel de aplicação, sem exigir outro script manual --
    -- documentado em
    -- https://www.postgresql.org/docs/16/sql-alterdefaultprivileges.html.
    ALTER DEFAULT PRIVILEGES FOR ROLE "${POSTGRES_USER}" IN SCHEMA public
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO "${AUTH_APP_ROLE}";
    ALTER DEFAULT PRIVILEGES FOR ROLE "${POSTGRES_USER}" IN SCHEMA public
        GRANT USAGE, SELECT ON SEQUENCES TO "${AUTH_APP_ROLE}";
EOSQL

echo "[01-create-app-role.sh] papel '${AUTH_APP_ROLE}' criado com privilégio mínimo (SELECT/INSERT/UPDATE/DELETE, sem DDL)."
