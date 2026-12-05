from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import Base, check_db_connection, engine
from app.models import PersonModel
from app.routers.people import router as people_router
from app.models import NfcCardModel, PersonModel
from app.routers.cards import router as cards_router



@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Controle de Acesso NFC",
    lifespan=lifespan,
)

app.include_router(people_router)
app.include_router(people_router)
app.include_router(cards_router)


@app.get("/health")
def health_check():
    return {"status": "ok", "message": "API funcionando"}


@app.get("/db-health")
def database_health():
    check_db_connection()
    return {"status": "ok", "database": "connected"}