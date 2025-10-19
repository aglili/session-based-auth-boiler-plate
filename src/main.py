from datetime import datetime

from fastapi import FastAPI

from src.database.config import initDB
from src.routes.routes_manager import V1_ROUTES

app = FastAPI(title="Session Based Authentication")


@app.on_event("startup")
def startup_events():
    initDB()


for router in V1_ROUTES:
    app.include_router(router=router, prefix="/api/v1")


@app.get("/health")
async def health_handler():
    return {"status": "ok", "time": datetime.utcnow()}
