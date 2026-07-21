"""
Configuración de la base de datos SQLite y gestión de sesiones usando SQLModel.
"""
from sqlmodel import SQLModel, Session, create_engine

# Es fundamental importar los modelos aquí para que SQLModel los reconozca al crear las tablas.
# Usamos "# noqa: F401" para decirle a ruff que ignore el error de "importación sin uso".
from models import Categoria, Libro  # noqa: F401

# Archivo SQLite generado (recordar no subir al repositorio)
sqlite_file_name = "data.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

# Creación del engine
engine = create_engine(sqlite_url, echo=False)


def create_db_and_tables() -> None:
    """
    Crea la base de datos y todas las tablas definidas en los modelos.
    """
    SQLModel.metadata.create_all(engine)


def get_session() -> Session:
    """
    Genera y retorna una nueva sesión para interactuar con la base de datos.
    """
    return Session(engine)