from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routers import voters, candidates, votes
from app import schemas, auth

# Crea las tablas en la base de datos si no existen (para este proyecto no usamos
# migraciones tipo Alembic, ya que SQLite + create_all es suficiente para la prueba).
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Sistema de Votaciones API",
    description="API RESTful para gestionar votantes, candidatos y votos.",
    version="1.0.0",
)

# CORS abierto para poder probar fácilmente desde Postman / un frontend local.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["Root"])
def root():
    return {"message": "Sistema de Votaciones API. Ve a /docs para ver la documentación interactiva."}


@app.post("/auth/login", response_model=schemas.Token, tags=["Auth"])
def login(credentials: schemas.LoginRequest):
    """
    Login de administrador (usuario: admin / contraseña: admin123, ver README).
    Devuelve un token JWT que debes mandar como 'Authorization: Bearer <token>'
    en los endpoints que crean o eliminan información.
    """
    if not auth.authenticate_user(credentials.username, credentials.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos.",
        )
    token = auth.create_access_token(data={"sub": credentials.username})
    return schemas.Token(access_token=token)


app.include_router(voters.router)
app.include_router(candidates.router)
app.include_router(votes.router)
