from fastapi import APIRouter, HTTPException
from sqlmodel import select #importo i metodi per le query
from app.data.db import SessionDep #importo la sessione collegata al databse

from app.models.registration import Registration

from app.models.user import User
from app.models.event import Event

router = APIRouter(
    prefix="/registration",
    tags=["registration"],
)

#GET/registration
"""restituisce tuttile registrazioni"""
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

