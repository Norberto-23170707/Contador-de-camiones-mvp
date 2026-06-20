import os

from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.database import Base, engine, SessionLocal
from app.crud import seed_datos
from app.routes import api, dashboard

APP_NAME = os.getenv("APP_NAME", "Conteo Pasajeros")

app = FastAPI(title=APP_NAME, version="1.0.0")

dashboard.templates.env.globals["app_name"] = APP_NAME

app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(api.router)
app.include_router(dashboard.router)


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)
    if os.getenv("SEED_DATA", "true").lower() in ("1", "true", "yes"):
        db = SessionLocal()
        try:
            seed_datos(db)
        finally:
            db.close()


@app.get("/health")
def health():
    return {"status": "ok", "app": APP_NAME}
