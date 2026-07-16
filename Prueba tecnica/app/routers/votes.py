import io
from fastapi import APIRouter, Depends, status, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # backend sin interfaz gráfica, necesario en servidor
import matplotlib.pyplot as plt

from app import schemas, crud, models
from app.database import get_db
from app.auth import get_current_user

router = APIRouter(prefix="/votes", tags=["Votos"])


@router.post("", response_model=schemas.VoteOut, status_code=status.HTTP_201_CREATED)
def cast_vote(
    vote: schemas.VoteCreate,
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user),
):
    """Emitir un voto (requiere voter_id y candidate_id)."""
    return crud.create_vote(db, vote)


@router.get("", response_model=list[schemas.VoteOut])
def list_votes(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    """Obtener todos los votos emitidos."""
    return crud.get_votes(db, skip=skip, limit=limit)


@router.get("/statistics", response_model=schemas.VoteStatistics)
def vote_statistics(db: Session = Depends(get_db)):
    """
    Estadísticas de la votación:
    - Total de votos por candidato
    - Porcentaje de votos por candidato
    - Total de votantes que han votado
    """
    return crud.get_statistics(db)


@router.get("/chart")
def vote_chart(db: Session = Depends(get_db)):
    """
    Genera una gráfica de barras (Votos vs Candidatos) usando pandas + matplotlib
    y la devuelve como imagen PNG.
    """
    candidates = db.query(models.Candidate).all()

    # Usamos pandas para organizar los datos antes de graficar, tal como pide el enunciado.
    df = pd.DataFrame(
        [{"name": c.name, "votes": c.votes} for c in candidates]
    )
    if df.empty:
        df = pd.DataFrame({"name": [], "votes": []})

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(df["name"], df["votes"], color="#4C72B0")
    ax.set_xlabel("Candidatos")
    ax.set_ylabel("Votos")
    ax.set_title("Resultados de la votación")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()

    buffer = io.BytesIO()
    fig.savefig(buffer, format="png")
    plt.close(fig)
    buffer.seek(0)

    return StreamingResponse(buffer, media_type="image/png")
