from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import select

from app.api.deliveries import router as deliveries_router
from app.api.endpoints import router as endpoints_router
from app.api.events import router as events_router
from app.api.health import router as health_router
from app.api.metrics import router as metrics_router
from app.database.database import Base, SessionLocal, engine
from app.models.workspace import Workspace


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        if db.scalar(select(Workspace).limit(1)) is None:
            db.add(Workspace(name="Default Workspace"))
            db.commit()
    yield


app = FastAPI(
    title="DispatchLab",
    description="Reliable webhook delivery and event operations platform",
    version="1.0.0",
    lifespan=lifespan,
)
app.include_router(health_router)
app.include_router(endpoints_router)
app.include_router(events_router)
app.include_router(deliveries_router)
app.include_router(metrics_router)
