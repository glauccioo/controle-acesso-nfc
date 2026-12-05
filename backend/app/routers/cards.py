from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import NfcCardModel, PersonModel

router = APIRouter(tags=["Cartões NFC"])


class Card(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    uid: str
    person_id: int
    active: bool


class CardCreate(BaseModel):
    uid: str = Field(
        min_length=4,
        max_length=32,
        pattern="^[0-9A-Fa-f]+$",
    )
    person_id: int


@router.get("/cards", response_model=list[Card])
def list_cards(db: Session = Depends(get_db)):
    query = select(NfcCardModel).order_by(NfcCardModel.id)
    return db.scalars(query).all()


@router.post(
    "/cards",
    response_model=Card,
    status_code=status.HTTP_201_CREATED,
)
def create_card(
    card_data: CardCreate,
    db: Session = Depends(get_db),
):
    person = db.get(PersonModel, card_data.person_id)

    if person is None:
        raise HTTPException(
            status_code=404,
            detail="Pessoa não encontrada",
        )

    if not person.active:
        raise HTTPException(
            status_code=409,
            detail="Não é possível associar um cartão a uma pessoa inativa",
        )

    normalized_uid = card_data.uid.strip().upper()

    query = select(NfcCardModel).where(NfcCardModel.uid == normalized_uid)
    existing_card = db.scalar(query)

    if existing_card is not None:
        raise HTTPException(
            status_code=409,
            detail="Este cartão já está cadastrado",
        )

    card = NfcCardModel(
        uid=normalized_uid,
        person_id=person.id,
        active=True,
    )

    db.add(card)
    db.commit()
    db.refresh(card)

    return card