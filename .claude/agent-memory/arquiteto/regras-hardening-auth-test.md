---
name: regras-hardening-auth-test
description: Regras não-negociáveis do joao para qualquer decisão de arquitetura de segurança neste projeto
metadata:
  type: feedback
---

Toda decisão técnica de segurança neste projeto (algoritmo de hash,
biblioteca de rate limit, forma de cifrar campo, etc.) precisa citar a
fonte/doc oficial que a embasa — nunca inventar função de segurança própria.
E toda função de segurança nova precisa vir acompanhada do teste
correspondente em `tests/`, sem exceção.

**Why:** regra explícita do joao pro processo de hardening deste repo de
portfólio de blue team — ele quer aprender o porquê, não só ter a tarefa
concluída, e um repo de segurança com solução própria não-citada perde
credibilidade como peça de portfólio.

**How to apply:** antes de propor qualquer controle novo, primeiro checar se
o comportamento já existe implicitamente no framework (ex.: Jinja2 autoescape
já cobre XSS, SQLAlchemy ORM já parametriza queries) — nesse caso a "etapa"
correta costuma ser só um teste de regressão que prova o comportamento, não
código novo. Quando não existir controle equivalente pronto na doc oficial
com teste viável em `pytest` (ex.: GRANTs de Postgres, dashboard do Grafana),
sinalizar isso explicitamente como exceção e pedir confirmação do joao antes
de seguir — não forçar um teste artificial nem pular a regra em silêncio. Ver
[[plano-hardening-auth-test]].
