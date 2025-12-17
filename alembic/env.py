from logging.config import fileConfig

from sqlalchemy import engine_from_config
from sqlalchemy import pool

from alembic import context
import os, sys
from dotenv import load_dotenv

# ---------------------------------------------------------
# CHANGE 1: Add the project root to the system path
# This allows Alembic to see your 'models.py' file.
# ---------------------------------------------------------
sys.path.append(os.getcwd())

# ---------------------------------------------------------
# CHANGE 2: Load the environment variables from .env
# ---------------------------------------------------------
load_dotenv()

# ---------------------------------------------------------
# CHANGE 3: Import your Base and Database URL
# Note: If your files are inside an 'app' folder, use:
# from app.models import Base
# If they are in the root folder, use:
# from models import Base
# ---------------------------------------------------------
try:
    from models import Base  # Try root import first
except ImportError:
    from app.models import Base # Fallback to app folder

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# ---------------------------------------------------------
# CHANGE 4: Set target_metadata to your model's metadata
# This tells Alembic: "Compare the DB to THIS code."
# ---------------------------------------------------------
target_metadata = Base.metadata

# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    # ---------------------------------------------------------
    # CHANGE 5: Overwrite the URL with the one from .env
    # ---------------------------------------------------------
    url = os.getenv("DATABASE_URL")
    
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    # ---------------------------------------------------------
    # CHANGE 6: Inject the Env Var into the config
    # ---------------------------------------------------------
    configuration = config.get_section(config.config_ini_section, {})
    configuration["sqlalchemy.url"] = os.getenv("DATABASE_URL")

    connectable = engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()