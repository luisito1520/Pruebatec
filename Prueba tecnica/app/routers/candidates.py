from typing import Optional
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session

from app import schemas, crud
from app.database import get_db
from app.auth import get_current_user

router = APIRouter(prefix="/candidates", tags=["Candidatos"])


@router.post("", response_model=schemas.CandidateOut, status_code=status.HTTP_201_CREATED)
def register_candidate(
    candidate: schemas.CandidateCreate,
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user),
):
    """Registrar un nuevo candidato."""
    return crud.create_candidate(db, candidate)


@router.get("", response_model=list[schemas.CandidateOut])
def list_candidates(
    skip: int = Query(0, ge=0, description="Cuántos registros saltar (paginación)"),
    limit: int = Query(10, ge=1, le=100, description="Máximo de registros a devolver"),
    party: Optional[str] = Query(None, description="Filtrar por partido político"),
    db: Session = Depends(get_db),
):
    """Obtener la lista de candidatos, con filtrado por partido y paginación."""
    return crud.get_candidates(db, skip=skip, limit=limit, party=party)
