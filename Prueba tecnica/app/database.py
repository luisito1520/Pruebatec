"""
Configuración de la conexión a la base de datos.

Usamos SQLite porque es una base de datos SQL real (cumple el requisito
del enunciado) y no necesita instalar un servidor aparte: el archivo
'votaciones.db' se crea solo la primera vez que se corre la app.

Si en el futuro quieres usar PostgreSQL o MySQL, SOLO tienes que cambiar
la variable SQLALCHEMY_DATABASE_URL de abajo, por ejemplo:

    PostgreSQL: "postgresql://usuario:password@localhost:5432/votaciones"
    MySQL:      "mysql+pymysql://usuario:password@localhost:3306/votaciones"

El resto del código (modelos, rutas, etc.) NO cambia, porque SQLAlchemy
se encarga de traducir a SQL para cualquiera de estas bases de datos.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

SQLALCHEMY_DATABASE_URL = "sqlite:///./votaciones.db"

# check_same_thread=False es necesario solo para SQLite, porque por defecto
# SQLite no permite que un mismo archivo se use desde varios hilos.
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base es la clase de la que heredan todos nuestros modelos (Voter, Candidate, Vote)
Base = declarative_base()


def get_db():
    """
    Dependencia de FastAPI: abre una sesión de base de datos por cada
    request y la cierra automáticamente al terminar, incluso si hubo un error.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
