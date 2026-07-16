"""
Esquemas Pydantic: definen la 'forma' de los datos que entran y salen de la API.

Diferencia clave con los modelos ORM (models.py):
- models.py describe las TABLAS de la base de datos.
- schemas.py describe el JSON que el cliente envía/recibe por HTTP.

Sufijos usados:
- 'Create': lo que el cliente manda para crear un recurso.
- sin sufijo: lo que la API responde (incluye id, y otros campos calculados).
"""
from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Optional, List
from datetime import datetime


# ---------- Voter ----------
class VoterCreate(BaseModel):
    name: str
    email: EmailStr


class VoterOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)  # permite leer desde el modelo ORM

    id: int
    name: str
    email: EmailStr
    has_voted: bool


# ---------- Candidate ----------
class CandidateCreate(BaseModel):
    name: str
    party: Optional[str] = None


class CandidateOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    party: Optional[str] = None
    votes: int


# ---------- Vote ----------
class VoteCreate(BaseModel):
    voter_id: int
    candidate_id: int


class VoteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    voter_id: int
    candidate_id: int
    created_at: Optional[datetime] = None


# ---------- Estadísticas ----------
class CandidateStat(BaseModel):
    candidate_id: int
    name: str
    party: Optional[str] = None
    total_votes: int
    percentage: float


class VoteStatistics(BaseModel):
    total_votes_cast: int
    total_voters_who_voted: int
    results: List[CandidateStat]


# ---------- Auth (bonus JWT) ----------
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    username: str
    password: str
