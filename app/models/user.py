from sqlmodel import SQLModel, Field #Field specifica le proprietà dei campi del  database

"""USER = {
    "username": "testuser",
    "name": "Test User",
    "email": "testuser@example.com",
}"""

#definiscouna classe contenente gli attirbuti che non sarà però collegata la database
#verrà in seguito utilizzata per la validazione dei dati
class user(SQLModel):
    username : str
    name : str
    email :str

#questa classe rappresenterà la tabella del db
class User(user, table = True):
    username : str = Field(primary_key=True) #chiave primaria

class NewUser(user):
    pass