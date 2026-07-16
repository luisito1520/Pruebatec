from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app import schemas, crud
from app.database import get_db
from app.auth import get_current_user

router = APIRouter(prefix="/voters", tags=["Votantes"])


@router.post("", response_model=schemas.VoterOut, status_code=status.HTTP_201_CREATED)
def register_voter(
    voter: schemas.VoterCreate,
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user),
):
    """Registrar un nuevo votante."""
    return crud.create_voter(db, voter)


@router.delete("/{voter_id}", status_code=status.HTTP_200_OK)
def remove_voter(
    voter_id: int,
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user),
):
    """Eliminar un votante."""
    crud.delete_voter(db, voter_id)
    return {"detail": "Votante eliminado correctamente."}
