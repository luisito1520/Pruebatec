"""
Funciones CRUD (Create, Read, Update, Delete): aquí vive la lógica de negocio.

Mantener esta lógica separada de las rutas (routers/) hace el código más
ordenado y más fácil de testear.
"""
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app import models, schemas


# ---------------- Voters ----------------
def get_voter_by_email(db: Session, email: str):
    return db.query(models.Voter).filter(models.Voter.email == email).first()


def get_voter(db: Session, voter_id: int):
    return db.query(models.Voter).filter(models.Voter.id == voter_id).first()


def create_voter(db: Session, voter: schemas.VoterCreate):
    # Validación 1: email único como votante
    if get_voter_by_email(db, voter.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ya existe un votante registrado con ese email.",
        )

    # Validación 2: un votante no puede estar ya registrado como candidato
    # (lo identificamos por nombre, ya que Candidate no tiene campo email
    # en el modelo de datos del enunciado).
    existing_candidate = (
        db.query(models.Candidate)
        .filter(models.Candidate.name.ilike(voter.name))
        .first()
    )
    if existing_candidate:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Esta persona ya está registrada como candidato y no puede ser votante.",
        )

    db_voter = models.Voter(name=voter.name, email=voter.email)
    db.add(db_voter)
    db.commit()
    db.refresh(db_voter)
    return db_voter


def delete_voter(db: Session, voter_id: int):
    db_voter = get_voter(db, voter_id)
    if not db_voter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Votante no encontrado."
        )
    db.delete(db_voter)
    db.commit()
    return db_voter


# ---------------- Candidates ----------------
def get_candidate(db: Session, candidate_id: int):
    return db.query(models.Candidate).filter(models.Candidate.id == candidate_id).first()


def get_candidates(db: Session, skip: int = 0, limit: int = 10, party: str | None = None):
    query = db.query(models.Candidate)
    if party:
        query = query.filter(models.Candidate.party.ilike(f"%{party}%"))
    return query.offset(skip).limit(limit).all()


def create_candidate(db: Session, candidate: schemas.CandidateCreate):
    # Validación: un candidato no puede estar ya registrado como votante
    existing_voter = (
        db.query(models.Voter).filter(models.Voter.name.ilike(candidate.name)).first()
    )
    if existing_voter:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Esta persona ya está registrada como votante y no puede ser candidato.",
        )

    db_candidate = models.Candidate(name=candidate.name, party=candidate.party)
    db.add(db_candidate)
    db.commit()
    db.refresh(db_candidate)
    return db_candidate


# ---------------- Votes ----------------
def get_votes(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Vote).offset(skip).limit(limit).all()


def create_vote(db: Session, vote: schemas.VoteCreate):
    voter = get_voter(db, vote.voter_id)
    if not voter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="El votante no existe."
        )

    if voter.has_voted:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Este votante ya emitió su voto.",
        )

    candidate = get_candidate(db, vote.candidate_id)
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="El candidato no existe."
        )

    # Crear el voto
    db_vote = models.Vote(voter_id=vote.voter_id, candidate_id=vote.candidate_id)
    db.add(db_vote)

    # Integridad de datos: actualizar has_voted y el conteo del candidato
    voter.has_voted = True
    candidate.votes += 1

    db.commit()
    db.refresh(db_vote)
    return db_vote


def get_statistics(db: Session) -> schemas.VoteStatistics:
    candidates = db.query(models.Candidate).all()
    total_votes = sum(c.votes for c in candidates)
    total_voters_voted = db.query(models.Voter).filter(models.Voter.has_voted == True).count()  # noqa: E712

    results = []
    for c in candidates:
        percentage = (c.votes / total_votes * 100) if total_votes > 0 else 0.0
        results.append(
            schemas.CandidateStat(
                candidate_id=c.id,
                name=c.name,
                party=c.party,
                total_votes=c.votes,
                percentage=round(percentage, 2),
            )
        )

    return schemas.VoteStatistics(
        total_votes_cast=total_votes,
        total_voters_who_voted=total_voters_voted,
        results=results,
    )
