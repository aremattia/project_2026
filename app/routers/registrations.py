from fastapi import APIRouter
from sqlmodel import select
from app.data.db import SessionDep

from app.models.registration import Registration

router = APIRouter(
    prefix="/registration",
    tags=["registration"],
)

#GET/registration
"""restituisce tutti le registrazioni"""
@router.get("")
def get_registration(session : SessionDep):

    query = select(Registration)
    reg = session.exec(query).all()

    return reg

#DELETE/registration
"""elimina tutte le registrazioni presenti"""
@router.delete("")
def delete_registration(session : SessionDep):

    query = select(Registration)
    registrazioni = session.exec(query).all()

    for reg in registrazioni:
        session.delete(reg)

    session.commit()

