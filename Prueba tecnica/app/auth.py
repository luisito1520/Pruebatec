"""
Autenticación básica con JWT (requisito opcional del enunciado).

Cómo funciona:
1. El cliente llama a POST /auth/login con un usuario y contraseña fijos
   (definidos abajo, solo para efectos de la prueba técnica).
2. Si son correctos, la API responde con un token JWT.
3. El cliente debe mandar ese token en el header:
       Authorization: Bearer <token>
   para poder usar los endpoints que crean o eliminan datos
   (POST /voters, POST /candidates, POST /votes, DELETE /voters/{id}).

Los GET (consultas) quedan abiertos para que sea fácil probar la API
y ver las estadísticas sin necesidad de loguearse.
"""
from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

# En un proyecto real esto vendría de variables de entorno (.env), nunca hardcodeado.
SECRET_KEY = "clave-secreta-para-la-prueba-tecnica-cambiar-en-produccion"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# Usuario "admin" fijo, solo para poder probar el flujo de login sin una tabla de usuarios.
FAKE_ADMIN_USER = {"username": "admin", "password": "admin123"}

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


def authenticate_user(username: str, password: str) -> bool:
    return username == FAKE_ADMIN_USER["username"] and password == FAKE_ADMIN_USER["password"]


def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(token: str = Depends(oauth2_scheme)) -> str:
    """Dependencia que protege los endpoints. Si el token es inválido, lanza 401."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No se pudo validar las credenciales",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        return username
    except JWTError:
        raise credentials_exception
