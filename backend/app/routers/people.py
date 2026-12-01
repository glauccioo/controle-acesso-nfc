from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import PersonModel

router = APIRouter(tags=["Pessoas"])

Role = Literal["funcionario", "administrador"]


class Person(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str = Field(min_length=2, max_length=80)
    role: Role
    active: bool


class PersonCreate(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    role: Role


class PersonStatusUpdate(BaseModel):
    active: bool


@router.get("/people", response_model=list[Person])
def list_people(db: Session = Depends(get_db)):
    query = select(PersonModel).order_by(PersonModel.id)
    return db.scalars(query).all()


@router.get("/people/{person_id}", response_model=Person)
def get_person(
    person_id: int,
    db: Session = Depends(get_db),
):
    person = db.get(PersonModel, person_id)

    if person is None:
        raise HTTPException(
            status_code=404,
            detail="Pessoa não encontrada",
        )

    return person


@router.post(
    "/people",
    response_model=Person,
    status_code=status.HTTP_201_CREATED,
)
def create_person(
    person_data: PersonCreate,
    db: Session = Depends(get_db),
):
    person = PersonModel(
        name=person_data.name,
        role=person_data.role,
        active=True,
    )

    db.add(person)
    db.commit()
    db.refresh(person)

    return person


@router.patch("/people/{person_id}/status", response_model=Person)
def update_person_status(
    person_id: int,
    status_data: PersonStatusUpdate,
    db: Session = Depends(get_db),
):
    person = db.get(PersonModel, person_id)

    if person is None:
        raise HTTPException(
            status_code=404,
            detail="Pessoa não encontrada",
        )

    person.active = status_data.active
    db.commit()
    db.refresh(person)

    return person