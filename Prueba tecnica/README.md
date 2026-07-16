# Sistema de Votaciones API

API RESTful hecha en **Python + FastAPI** para gestionar votantes, candidatos y votos, con estadísticas de resultados.

## Tecnologías usadas

- **FastAPI** — framework web para construir la API.
- **SQLAlchemy + SQLite** — ORM y base de datos SQL. (SQLite se eligió para que el proyecto corra sin instalar un servidor de base de datos aparte; el código está escrito para poder cambiar a PostgreSQL/MySQL modificando solo una línea en `app/database.py`).
- **JWT (python-jose)** — autenticación para proteger los endpoints de escritura (bonus del enunciado).
- **Pandas + Matplotlib** — generación de la gráfica de resultados de la votación.
- **Swagger UI** (incluido automáticamente por FastAPI) — documentación interactiva de la API.

## Estructura del proyecto

```
votaciones/
├── app/
│   ├── main.py          # Punto de entrada de la app, login
│   ├── database.py      # Configuración de la conexión SQL
│   ├── models.py        # Modelos ORM (Voter, Candidate, Vote)
│   ├── schemas.py        # Esquemas Pydantic (validación de entrada/salida)
│   ├── crud.py           # Lógica de negocio y validaciones
│   ├── auth.py           # Autenticación JWT
│   └── routers/
│       ├── voters.py
│       ├── candidates.py
│       └── votes.py
├── requirements.txt
└── README.md
```

## Cómo ejecutar el proyecto localmente

### 1. Clonar el repositorio e instalar dependencias

```bash
git clone <URL_DE_TU_REPOSITORIO>
cd votaciones
python -m venv venv
source venv/bin/activate       # En Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Levantar el servidor

```bash
uvicorn app.main:app --reload
```

La API quedará corriendo en `http://localhost:8000`.

La base de datos (`votaciones.db`) se crea automáticamente al iniciar el servidor por primera vez, no requiere pasos adicionales.

### 3. Ver la documentación interactiva (Swagger)

Abre en tu navegador: **http://localhost:8000/docs**

Ahí puedes probar todos los endpoints directamente desde el navegador.

## Autenticación

Los endpoints que **crean o eliminan** datos (`POST /voters`, `DELETE /voters/{id}`, `POST /candidates`, `POST /votes`) requieren un token JWT.

Los endpoints de **consulta** (`GET /candidates`, `GET /votes`, `GET /votes/statistics`, `GET /votes/chart`) son públicos para facilitar las pruebas.

Credenciales de prueba:
- usuario: `admin`
- contraseña: `admin123`

### Obtener el token

```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'
```

Respuesta:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

Usa ese `access_token` en el header `Authorization: Bearer <token>` de las siguientes peticiones.

## Ejemplos de uso (curl)

### Registrar un candidato

```bash
curl -X POST http://localhost:8000/candidates \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"name": "Ana Torres", "party": "Partido Verde"}'
```

### Registrar un votante

```bash
curl -X POST http://localhost:8000/voters \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"name": "Luis Perez", "email": "luis@example.com"}'
```

### Emitir un voto

```bash
curl -X POST http://localhost:8000/votes \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"voter_id": 1, "candidate_id": 1}'
```

### Ver lista de candidatos (con filtro y paginación)

```bash
curl "http://localhost:8000/candidates?skip=0&limit=10&party=Verde"
```

### Ver todos los votos

```bash
curl http://localhost:8000/votes
```

### Ver estadísticas

```bash
curl http://localhost:8000/votes/statistics
```

Respuesta de ejemplo:
```json
{
  "total_votes_cast": 3,
  "total_voters_who_voted": 3,
  "results": [
    {
      "candidate_id": 1,
      "name": "Ana Torres",
      "party": "Partido Verde",
      "total_votes": 2,
      "percentage": 66.67
    },
    {
      "candidate_id": 2,
      "name": "Carlos Ruiz",
      "party": "Partido Azul",
      "total_votes": 1,
      "percentage": 33.33
    }
  ]
}
```

### Descargar la gráfica de resultados (PNG generado con Pandas + Matplotlib)

```bash
curl http://localhost:8000/votes/chart -o resultados.png
```

Ejemplo de la gráfica generada:

![Gráfica de resultados](chart_test.png)

## Validaciones implementadas

- Un email de votante no se puede repetir.
- Una persona no puede estar registrada al mismo tiempo como votante y como candidato (se valida por nombre, ya que el modelo de `Candidate` definido en el enunciado no incluye email).
- Un votante solo puede emitir un voto: si `has_voted = true`, el endpoint `POST /votes` devuelve error 400.
- Se valida que `candidate_id` exista antes de registrar el voto.
- Al emitir un voto se actualiza automáticamente `has_voted` del votante y se incrementa `votes` del candidato, dentro de la misma transacción.
- Los endpoints de escritura devuelven 401 si no se manda un token JWT válido.

## Notas de diseño (para la entrevista)

- Se separó la lógica en capas: `models` (tablas) → `schemas` (validación de entrada/salida con Pydantic) → `crud` (reglas de negocio) → `routers` (endpoints HTTP). Esto facilita agregar tests o cambiar de base de datos sin tocar el resto del código.
- Se usó `response_model` en cada endpoint para que FastAPI valide y documente automáticamente la forma de las respuestas.
- La gráfica se generó con un endpoint (`GET /votes/chart`) en lugar de un script aparte, para que quede integrada a la API y se pueda regenerar en cualquier momento con los datos actuales.
