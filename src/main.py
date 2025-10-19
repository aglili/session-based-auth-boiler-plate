from datetime import datetime

from fastapi import FastAPI

from src.database.config import initDB

app = FastAPI(title="Session Based Authentication")


@app.on_event("startup")
def startup_events():
    initDB()


@app.get("/health")
async def health_handler():
    return {"status": "ok", "time": datetime.utcnow()}
