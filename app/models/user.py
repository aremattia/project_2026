from sqlmodel import SQLModel, Field #Field specifica le proprietà dei campi del  database"

#creo una classe con la specifica di tutti gli attributi per gli utenti
class user(SQLModel):
    username : str
    name : str
    email :str

#questa classe rappresenterà la tabella del db
class User(user, table = True):
    username : str = Field(primary_key=True) #chiave primaria

#classe per la creazione di un nuovo utente
class NewUser(user):
    pass