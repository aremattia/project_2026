from fastapi import APIRouter, HTTPException
from sqlmodel import select #importo i metodi per le query
from app.data.db import SessionDep #importo la sessione collegata al databse

from app.models.user import User, NewUser

router = APIRouter(
    prefix="/users",
    tags=["users"],
)

#GET/users
""" restituisce una lista con tutti gli utenti registrati"""
@router.get("")
def get_users(session : SessionDep):

    query = select(User)
    user = session.exec(query).all()

    return user

#POST/users
"""permette la registrazione di un nuovo utente"""
@router.post("")
def post_users(session : SessionDep, user : NewUser):

    #verifico tramite una query che non ci sia già un utente con lo stesso username
    query = select(User).where( User.username == user.username)
    user_db = session.exec(query).first()

    #se è già presente interrompo l'esecuzione
    if user_db is not None:
        raise HTTPException(
            status_code = 409,
            detail = " username non valido "
        )

    #se non è presente effettuo la registrazione

    new_user = User.model_validate(user)

    session.add(new_user)
    session.commit()
    session.refresh(new_user)

    return new_user

#GET/users/{username}
"""restituisci i dettagli di un utente"""
@router.get("/{username}")
def get_username(session : SessionDep, username : str):

    query = select(User).where( User.username == username )
    user_db = session.exec(query).first()

    if user_db is None:
        raise HTTPException(
            status_code = 409,
            detail = " username non valido "
        )

    return user_db

#DELETE/users
"""elimina tutti gli utenti presenti nel database"""
@router.delete("")
def delete_users(session : SessionDep):

    #recupero tutti gli elementi
    query = select(User)
    users = session.exec(query).all()

    for user  in users:
        session.delete(user)

    session.commit()


#DELETE/users/{username}
"""elimina solamente l'utente selezionato """
@router.delete("/{username}")
def delete_username(session : SessionDep, username: str):

    #recupero tutti gli elementi
    query = select(User).where(User.username == username)
    user = session.exec(query).first()

    session.delete(user)
    session.commit()
