---
name: plano-hardening-auth-test
description: Plano de 12 etapas sequenciais pra levar auth-test a cobrir a checklist "SOC-level" do joao
metadata:
  type: project
---

Plano completo registrado em
`/workspace/mega-brain/04-projetos/atlas/plano-hardening-auth-test.md`
(2026-08-10), com diagrama em
`/workspace/docs/diagrams/auth-test-hardening-compose.drawio`.

Estado no momento do plano: RBAC, hash de senha (scrypt via Werkzeug), CSRF
(synchronizer token pattern próprio), headers de segurança manuais, rate
limit só em `/login`, e Fernet pra dado em repouso (`Secret.ciphertext`) já
existiam e já tinham teste — não foram replanejados do zero. O trabalho
proposto é majoritariamente (a) tornar explícito/citável o que hoje é
implícito (parâmetros de hash, fonte dos headers), (b) estender rate limit e
validação de entrada além do `/login`, e (c) construir do zero observability
(Prometheus/Grafana) e least-privilege de Postgres, que não existiam.

**Revisão 2026-08-10 (mesmo dia, depois da primeira leitura do joao):** as
duas pendências que eu tinha deixado em aberto foram decididas por ele.
(1) Argon2id entra já nesta rodada como algoritmo de hash — não como upgrade
opcional — via `argon2-cffi`, com despacho de verificação por prefixo do
hash (`$argon2` vs. formato scrypt legado do Werkzeug) e rehash-on-login
pra migrar contas existentes sem forçar reset de senha (Etapa 3 do plano,
citando a seção "Upgrading Legacy Hashes" do OWASP Password Storage Cheat
Sheet). (2) As etapas de infra sem `pytest` viável (GRANT de Postgres —
Etapa 11 — e stack de observabilidade — Etapa 12) deixaram de depender de
validação manual: viraram Etapa 13, um script `scripts/smoke_infra.py` que
sobe o compose de verdade, verifica `/metrics` do Flask e do
`postgres_exporter`, saúde do Grafana, e que o papel de Postgres restrito
falha ao tentar operação fora do seu escopo — e derruba o compose no final.
Isso fechou a única exceção que restava à regra "toda função tem teste, sem
exceção" (ver [[regras-hardening-auth-test]]) — não sobrou mais nenhuma
etapa do plano validada só manualmente.

Nota operacional: o arquivo do plano em `mega-brain/04-projetos/atlas/`
já sumiu do disco uma vez entre uma chamada de ferramenta e outra na mesma
sessão (provável reset de estado do container) — os arquivos de memória
do agente aqui em `.claude/agent-memory/` sobreviveram. Ao retomar este
projeto, sempre confirmar com `ls`/`git status` no `mega-brain` que o plano
ainda existe antes de assumir que está atualizado.

Decisão explícita de **não** trocar CSRF próprio por Flask-WTF/CSRFProtect
nem headers manuais por Flask-Talisman — ambos já implementam o padrão
oficial documentado (OWASP CSRF Cheat Sheet / OWASP Secure Headers Project)
e trocar por biblioteca equivalente seria refatoração ampla sem ganho
funcional, contra a regra do workflow de não misturar refactor amplo numa
etapa.

**Why:** joao pediu planejamento (não implementação) pra alimentar o
workflow já registrado em [[workflow-criador-software-auth-test]], que exige
branch isolada e autorização humana antes de qualquer commit/push.

**How to apply:** ao retomar este projeto, ler o plano completo antes de
propor qualquer etapa nova — ele já mapeia o que está feito vs. o que falta
por item da checklist original (cadastro, hash de senha, SQLi/XSS/API,
proteção de BD, firewall local/dev, testes, dashboard local/dev).
