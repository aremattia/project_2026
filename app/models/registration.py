from sqlmodel import SQLModel, Field

#unica classe per la registrazione degli utenti agli eventi,
#rappresenterà la tabella di assocciazione tra eventi e utenti
class Registration(SQLModel, table=True):
    username: str = Field(primary_key=True, foreign_key="user.username")
    event_id: int = Field(primary_key=True, foreign_key="event.id")
