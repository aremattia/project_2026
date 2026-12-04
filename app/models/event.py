from sqlmodel import SQLModel, Field
from datetime import datetime

#classe per la definzione degli eventi, inserisco tutti gli attributi
#eccetto id, che sarà implementato in seguito in modo automatico
class event(SQLModel):
    title : str
    description : str
    date : datetime
    location : str

#definisco la classe rappresentate la tabella nel db
class Event(event, table=True):
    id : int | None = Field(default=None, primary_key=True)
    #la combianzione di int, default, primary permette l'implementazione automatica e univoca.

#modello per la creazione di un nuovo evento
class NewEvent(event):
    pass
