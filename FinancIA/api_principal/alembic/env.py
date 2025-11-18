from logging.config import fileConfig
from sqlalchemy import engine_from_config
from sqlalchemy import pool
from alembic import context
import sys
import os

# ---------------------------------------------------------
# CONFIGURAÇÃO DE IMPORTS (permite Alembic ver os models)
# ---------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

from database import DATABASE_URL  # URL async usada pela API
from models import Base             # metadados das tabelas

# ---------------------------------------------------------
# CONFIG ALEMBIC
# ---------------------------------------------------------
config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# ---------------------------------------------------------
# Converter URL async → sync (necessário para Alembic)
# ---------------------------------------------------------
def make_sync_url(url: str) -> str:
    """
    Alembic NÃO aceita asyncpg.
    Aqui convertemos:
    postgresql+asyncpg → postgresql+psycopg2
    """
    return url.replace("postgresql+asyncpg", "postgresql+psycopg2")

# Substitui automaticamente a URL do alembic.ini
config.set_main_option("sqlalchemy.url", make_sync_url(DATABASE_URL))

target_metadata = Base.metadata


# ---------------------------------------------------------
# MIGRAÇÃO OFFLINE
# ---------------------------------------------------------
def run_migrations_offline():
    url = config.get_main_option("sqlalchemy.url")

    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


# ---------------------------------------------------------
# MIGRAÇÃO ONLINE
# ---------------------------------------------------------
def run_migrations_online():
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


# ---------------------------------------------------------
# EXECUTAR MIGRAÇÕES
# ---------------------------------------------------------
if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
