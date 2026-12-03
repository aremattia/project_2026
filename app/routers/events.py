from fastapi import APIRouter, HTTPException
from sqlmodel import select #importo i metodi per le query
from app.data.db import SessionDep #importo la sessione collegata al databse

from app.models.event import Event, NewEvent
from app.models.user import user,User
from app.models.registration import Registration
#timedelta mi permette di andare a sommare 24h all'orario attuale
from datetime import datetime,timezone, timedelta

router = APIRouter(
    prefix="/events",
    tags=["events"],
)

#GET -> ricerca una risorsa
"""restituisce tutti gli eventi che devono verificarsi, 
recuperando data e ora attuali
datetime, timezone -> recupera data e ora con fusorario
"""
@router.get("")
def get_events(session : SessionDep) -> list[Event]:

    now = datetime.now(timezone.utc)#recupero data e ora attuali
    query = select(Event).where(Event.date >= now)#query
    #query = select(Event)
    #esegue l'interrogazione al db, salvando in events
    events = session.exec(query).all()
    return events


#POST -> creazione di una risorsa

"""permette di recuperare i dati inseriti in input, 
inviandoli al db per creare un nuovo evento"""
@router.post("")
def post_events(session : SessionDep, event: NewEvent):

    #recupero data odierna
    now = datetime.now(timezone.utc)
    time = now + timedelta(hours=24)
    #recupero la data inserita, per verificare appunto sei il vincolo è rispettato
    #vado poi a convertire il fusorario per la convenzione utilizzata nel codice
    event_date = event.date
    if event_date.tzinfo is not None:
        event_date = event_date.astimezone(timezone.utc)
    else:
        event_date = event_date.replace(tzinfo=timezone.utc)

    #verifico che la data inserita rispetti il vincolo
    if event_date < time:
        raise HTTPException(
            status_code=400,
            detail="l'evento presenta una data non valida\nl'evento deve essere aggiunto con un giorno di anticipo"
        )

    #recupero tutti i dati del nuovo evento
    new_event = Event.model_validate(event)
    new_event.date = event_date

    #invio i dati al db salvando il nuovo evento
    session.add(new_event)
    session.commit()
    session.refresh(new_event)

    return new_event

#GET/events/{id}
"""metodo get che restituisce i detagli di un evento
l'utente preme details e vengono restituiti tutti i dettagli di quell'evento"""
@router.get("/{id}")#in questo modo l'id viene recuperato automaticamente
def get_events_id(session : SessionDep, id : int):

    query = select (Event).where(Event.id == id)
    event = session.exec(query).first() #first meglio perchè recupera il primo risultato senza sollevare eccezioni
    return event


#PUT/event/{id}
"""metodo che permette la mdoifica di un evento già presente
dopo aver cliccato per visualizzare i dettagli è possibile modificare l'evento
aggiungiamo un vincolo ovvero che l'eventuale modifica della data rispetti il vincolo prima imposto 
quindi che la modifica della data sia effettuata al massimo il giorno prima dell'evento
"""

@router.put("/{id}")
def put_events(session : SessionDep, id : int, put_event : NewEvent):

    #recupero con l'id l'evento già esistente
    query = select(Event).where(Event.id == id)
    event = session.exec(query).first()

    #vincolo sulle 24h
    now = datetime.now(timezone.utc)
    time = now + timedelta(hours=24)

    event_date = put_event.date
    if event_date.tzinfo is not None:
        event_date = event_date.astimezone(timezone.utc)
    else:
        event_date = event_date.replace(tzinfo=timezone.utc)

    #verifico che la data inserita rispetti il vincolo
    if event_date < time:
        raise HTTPException(
            status_code=400,
            detail="l'evento presenta una data non valida\nl'evento deve essere aggiunto con un giorno di anticipo"
        )

    #aggiorno tutti gli attributi
    event.date = event_date

    event.title = put_event.title
    event.description = put_event.description
    event.location = put_event.location

    # invio i dati al db che modificano un evento già esistente
    session.add(event)
    session.commit()
    session.refresh(event)
    return event


#POST/events/{id}/register
"""questa API mi permette di registrare un utente ad un evento, 
verifico che  non ci sia già una resistrazione da parte dell'utente per lo stesso evento"""

@router.post("/{id}/register")
def register_event(session : SessionDep, id : int, new_user : user):

    #recupero prima l'evento,fornito dall'id
    query = select(Event).where(Event.id == id)
    event = session.exec(query).first()

    #sommo 8 ore all'orario attuale
    now = datetime.now(timezone.utc)
    time = now + timedelta(hours=8)

    event_data = event.date #recupero la data dell'evento

    #uniformo il fusorario
    if event_data.tzinfo is not None:
        event_data = event.date.astimezone(timezone.utc)
    else:
        event_data = event.date.replace(tzinfo=timezone.utc)

    #se mancano meno di otto ore blocco l'esecuzione del codice
    if event_data < time:
        raise HTTPException(
            status_code=400,
            detail = "tempo per la prenotazione scaduto"
        )

    #verifico se l'utente è gia regiatrato a quell'evento
    query = select(User).where(User.username == new_user.username)
    esiste = session.exec(query).first()

    #se non esiste creo una nuovo riga per registrare l'utente nella tabella user
    if esiste is None:
        esiste = User.model_validate(new_user)
        session.add(esiste)
        session.flush()

    #vincolo -> verifico che non sia prensente una registraizone da perte dello stesso utente per lo stesso evento
    query = select(Registration).where(
        Registration.username == new_user.username,
        Registration.event_id == id
    )
    #invio la query e verifico
    registration = session.exec(query).first()

    if registration is not None:
        raise HTTPException(
            status_code=409,
            detail="Registrazione già esistente"
        )

    #se non esiste la creo
    new_registration = Registration(
        username=new_user.username,
        event_id=id
    )

    session.add(new_registration)
    session.commit()
    session.refresh(new_registration)

    return new_registration

#DELETE/events
"""elimina tutti gli eventi presenti nel database"""
@router.delete("")
def delete_events(session : SessionDep):

    #recupero tutti gli elementi
    query = select(Event)
    events = session.exec(query).all()

    for event  in events:
        session.delete(event)

    session.commit()


#DELETE/events/{id}
"""elimina un determinato evento, id recuperato in automatico"""
@router.delete("/{id}")
def delete_event_id(session : SessionDep, id : int):

    #recupero tutti gli elementi
    query = select(Event).where(Event.id == id)
    event = session.exec(query).first()

    session.delete(event)
    session.commit()
