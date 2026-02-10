from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import weather, records, export

app = FastAPI(title="Weather API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(weather.router)
app.include_router(records.router)
app.include_router(export.router)
