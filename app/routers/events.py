from fastapi import APIRouter, HTTPException
from sqlmodel import select #importo i metodi SQL
from app.data.db import SessionDep #permette alle API di collegarsi in modo automatico al db
from pydantic import ValidationError
#importo i modelli eventi, utente e registrazione
from app.models.event import Event, NewEvent
from app.models.user import User, NewUser
from app.models.registration import Registration
#timedelta mi permette di andare a sommare 24h all'orario attuale
from datetime import datetime,timezone, timedelta

#definisco il router che permette il collegamento tra le varie API
router = APIRouter(
    prefix="/events",
    tags=["events"],
)

#GET -> ricerca una risorsa
"""restituisce tutti gli eventi"""
"""VINCOLO -> visualizza i soli eventi che devono ancora verificarsi"""
@router.get("")
def get_events(session : SessionDep) -> list[Event]:

    #recupero la data e l'ora attuale
    now = datetime.now(timezone.utc)#recupero data e ora attuali
    query = select(Event).where(Event.date >= now)#query

    #query = select(Event) se avessi voluto tutti gli eventi, anche quelli passati
    #esegue l'interrogazione al db, salvando in events
    events = session.exec(query).all()
    return events


#POST -> creazione di una risorsa
"""creazione di un nuovo evento"""
"""event di tipo NewEvent effettua in automatico la validazione dei dati in input"""
"""VINCOLO -> tutti i cambi devono contenere qualcosa"""
"""VINCOLO -> la descrizone deve contente almeno 15 caratteri"""
"""VINCOLO -> l'evento deve essere caricato almeno 24h prima del suo inizio"""

@router.post("")
def post_events(session : SessionDep, event: NewEvent):

    #verifico che tutti i campi contegano qualcosa
    if not event.title.strip() or not event.description.strip() or not event.location.strip():
        # se non è rispettato interrompo l'esecuzione dell'API
        raise HTTPException(
            status_code=400, #codice errore 400 -> i dati inseriti dall'utente non sono validi
            detail="inserire tutte le informazioni richieste "
        )

    # verifico che la descrizione contenga almeno 15 caratteri
    if len(event.description.strip()) < 15:
        raise HTTPException(
            status_code=400,
            detail="descrivere l'evento con almeno 15 caratteri"
        )

    #recupero data odierna
    now = datetime.now(timezone.utc)
    time = now + timedelta(hours=24)

    #recupero la data inserita, per verificare appunto sei il vincolo è rispettato
    event_date = event.date

    #converto la data e il fusorario secondo la convenzione UTC
    if event_date.tzinfo is not None:
        event_date = event_date.astimezone(timezone.utc)
    else:
        event_date = event_date.replace(tzinfo=timezone.utc)

    #verifica del vincolo riguardo le 24h di anticipo
    if event_date < time:
        raise HTTPException(
            status_code=400,
            detail="l'evento deve essere registrato almeno 24h prima "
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
"""restituisce i dettagli di un determinato evento"""
"""VINCOLO -> verifico che l'evento esista"""
@router.get("/{id}")#in questo modo l'id viene recuperato automaticamente
def get_events_id(session : SessionDep, id : int):

    query = select(Event).where(Event.id == id)
    event = session.exec(query).first()  # first meglio perchè recupera il primo risultato senza sollevare eccezioni

    #verifico il rispetto del vincolo
    if event is None:
        raise HTTPException(
            status_code=404, # codice 404 -> not found
            detail = "evento non trovato"
        )

    return event


#PUT/event/{id}
"""modifica dei dettagli di un evento già presente nel db"""
"""VINCOLO -> verifico che l'evento esista"""
"""VINCOLO -> i dati modificati non devono contene solamente uno spazio"""
"""VINCOLO -> in caso di modifica della descrizione devono essere rispettati i 15 caratteri"""
"""VINCOLO -> in caso di modifica della data, verifico che si rispettino le 24h di anticipo"""
@router.put("/{id}")
def put_events(session : SessionDep, id : int, put_event : dict):

    #recupero con l'id l'evento già esistente
    query = select(Event).where(Event.id == id)
    event = session.exec(query).first()

    #verifico che l'evento esista
    if event is None:
        raise HTTPException(
            status_code = 404, # not found
            detail = "evento non trovato"
        )

    #recupero tutti i dati passati come dizionario
    dettagli = {
        "title": put_event.get("title",event.title),
        "description": put_event.get("description", event.description),
        "date": put_event.get("date", event.date),
        "location": put_event.get("location", event.location)
    }

    # verifico cìla conformità dei dati con le classi
    try:
        new_event = NewEvent.model_validate(dettagli)
    except ValidationError as errore:
        raise HTTPException(
            status_code=422, # i dati inseriti non rispettano la conformità
            detail=str(errore)
        )

    #verifico che nessuno dei campi modificati sia vuoto o contega solamente uno spazio
    if (
            ("title" in put_event and not new_event.title.strip())
            or
            ("description" in put_event and not new_event.description.strip())
            or
            ("location" in put_event and not new_event.location.strip())
    ):
        raise HTTPException(
            status_code=400,
            detail="informazioni inserite non valide"
        )


    #verifico che si rispetti il vincolo in caso di modifica della data
    if "date" in put_event:
        now = datetime.now(timezone.utc)
        time = now + timedelta(hours=24)

        event_date = new_event.date

        #unifiormo il fusorario secondo la convensione UTC
        if event_date.tzinfo is not None:
            event_date = event_date.astimezone(timezone.utc)
        else:
            event_date = event_date.replace(tzinfo=timezone.utc)

        #verifica del vincolo data
        if event_date < time:
            raise HTTPException(
                status_code=400,
                detail="data inserita non valita"
            )

        #aggiorno la data
        event.date = event_date

    #verifico che l'eventuale modifica della descrizione rispetti i 15 caratteri'
    if "description" in put_event:

        if len(new_event.description.strip()) < 15:
            raise HTTPException(
                status_code=400,
                detail="descrivere l'evento con almeno 15 caratteri"
            )

        event.description = new_event.description


    event.title = new_event.title
    event.location = new_event.location

    # invio i dati al db che modificano un evento già esistente
    session.add(event)
    session.commit()
    session.refresh(event)
    return event


#POST/events/{id}/register
"""registrazione di un utente ad un evento"""
"""VINCOLO -> la registrazione deve avvenire al massimo 8 ore prima dell'inizio"""
@router.post("/{id}/register")
def register_event(session : SessionDep, id : int, new_user : NewUser):

    #recupero prima l'evento,fornito dall'id
    query = select(Event).where(Event.id == id)
    event = session.exec(query).first()

    #verifico che l'evento esista
    if event is None:
        raise HTTPException(
            status_code = 404, # not found
            detail = "evento non trovato"
        )


    #recupero l'ora attuale e ci sono 8 ore
    now = datetime.now(timezone.utc)
    time = now + timedelta(hours=8)

    event_data = event.date #recupero la data dell'evento

    #uniformo il fusorario secondo la convenzione UTC
    if event_data.tzinfo is not None:
        event_data = event.date.astimezone(timezone.utc)
    else:
        event_data = event.date.replace(tzinfo=timezone.utc)

    #verifico il rispetto del vincolo delle 8 ore
    if event_data < time:
        raise HTTPException(
            status_code=400,
            detail = "tempo per la prenotazione scaduto"
        )

    #ricerco la registrazione dell'utente nel database
    query = select(User).where(User.username == new_user.username)
    esiste = session.exec(query).first()

    #vincolo -> verifico che non sia prensente una registraizone da perte dello stesso utente per lo stesso evento
    query = select(Registration).where(
        Registration.username == new_user.username,
        Registration.event_id == id
    )
    registration = session.exec(query).first()

    #se è presente già una registrazione interrompo l'esecuzione
    if registration is not None:
        raise HTTPException(
            status_code=409,
            detail="Registrazione già esistente"
        )

    #se non esiste nessun utente, lo registro
    if esiste is None:
        esiste = User.model_validate(new_user)
        session.add(esiste)
        session.flush()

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

    #per ogni evento esegiuo la delete
    for event  in events:
        session.delete(event)

    session.commit()


#DELETE/events/{id}
"""elimina un determinato evento, id recuperato in automatico"""
"""VINCOLO -> verifico che l'evento esista realmente"""
@router.delete("/{id}")
def delete_event_id(session : SessionDep, id : int):

    #recupero tutti gli elementi
    query = select(Event).where(Event.id == id)
    event = session.exec(query).first()

    #interrompo se l'evento non esiste
    if event is None:
        raise HTTPException(
            status_code=404,
            detail="evento non trovato"
        )

    session.delete(event)
    session.commit()
