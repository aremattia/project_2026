from sqlmodel import SQLModel, Field
from datetime import datetime

"""EVENT = {
    "title": "Test Event",
    "description": "A test description",
    "date": "2025-06-01T10:00:00",
    "location": "Test Location",
}"""

#definisco la classe per la validazione dei dati
#non inserisco id perche deve essere implementato in automatico non deve essere richiesto
class event(SQLModel):
    title : str
    description : str
    date : datetime
    location : str

#definisco la classe collegata al db
class Event(event, table=True):
    id : int | None = Field(default=None, primary_key=True)
    #la combianzione di int, default, primary permette l'implementazione automatica e univoca.

#modello per la creazione di un nuovo evento
class NewEvent(event):
    pass
