from fastapi import APIRouter, HTTPException
from sqlmodel import select #importo i metodi per le query
from app.data.db import SessionDep #importo la sessione collegata al databse

from app.models.user import User, NewUser

router = APIRouter(
    prefix="/users",
    tags=["users"],
)

#GET/users
"""restituisce tutti gli utenti prensenti nel db"""
@router.get("")
def get_users(session : SessionDep):

    query = select(User)
    user = session.exec(query).all()

    return user

#POST/users
"""registrazione di un nuovo evento"""
"""la validazione dei dati avviene in automatico con NewUser"""
"""VINCOLO -> nessun campo può essere vuoto"""
"""VINCOLO -> l'email deve univoca"""
"""verifico che non ci sia un utente con lo stesso username"""
@router.post("")
def post_users(session : SessionDep, user : NewUser):

    # verifico che tutti i campi contegano qualcosa
    if not user.username.strip() or not user.name.strip() or not user.email.strip():
        # se non è rispettato interrompo l'esecuzione dell'API
        raise HTTPException(
            status_code=400,  # codice errore 400 -> i dati inseriti dall'utente non sono validi
            detail="inserire tutte le informazioni richieste "
        )

    #verifico che non ci sia già un utente on lo stesso username
    query = select(User).where( User.username == user.username )
    user_db = session.exec(query).first()

    #se è già presente interrompo l'esecuzione
    if user_db is not None:
        raise HTTPException(
            status_code = 409,
            detail = " username non valido "
        )

    #verifico che l'email non sia già assocciata ad un'utente
    query = select(User).where( User.email == user.email )
    user_db = session.exec(query).first()

    #se è già presente interrompo l'esecuzione
    if user_db is not None:
        raise HTTPException(
            status_code = 409,
            detail = " email non valida "
        )

    #se non è presente effettuo la registrazione
    new_user = User.model_validate(user)

    session.add(new_user)
    session.commit()
    session.refresh(new_user)

    return new_user

#GET/users/{username}
"""restituisci i dettagli di un utente"""
"""verifico che l'utente esista"""
@router.get("/{username}")
def get_username(session : SessionDep, username : str):

    #cerco nel database l'utente con l'username fornito
    query = select(User).where( User.username == username )
    user_db = session.exec(query).first()

    #verifico che esista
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

    #elimino tutti gli utenti
    for user  in users:
        session.delete(user)

    session.commit()


#DELETE/users/{username}
"""elimina l'utente corrispondente a quell'username, se esiste"""
@router.delete("/{username}")
def delete_username(session : SessionDep, username: str):

    #recupero tutti gli elementi
    query = select(User).where(User.username == username)
    user = session.exec(query).first()

    if user is None:
        raise HTTPException(
            status_code = 409,
            detail = " username non valido "
        )

    session.delete(user)
    session.commit()
