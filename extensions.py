"""Instâncias de extensões compartilhadas entre app.py, models.py e cli.py.

Ficam num módulo separado para evitar import circular: models.py precisa de
`db`, e app.py precisa tanto de `db` quanto de `models`.
"""
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
