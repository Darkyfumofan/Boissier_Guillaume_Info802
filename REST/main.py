import os
import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from routes.trip_planner import planifier_voyage

app = FastAPI(title="Gateway REST API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

GRAPHQL_SERVICE_URL = os.getenv("GRAPHQL_SERVICE_URL")
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

@app.get("/")
async def read_index():
    return FileResponse(os.path.join(BASE_DIR, "static/index.html"))

@app.get("/planifier-voyage")
async def planifier(depart: str, arrivee: str, autonomie_km: int):
    print(f">>> RECU : {depart} vers {arrivee} | Autonomie : {autonomie_km}km")
    return await planifier_voyage(depart, arrivee, autonomie_km)

@app.get("/voitures")
async def liste_voitures():
    url_graphql = f"{os.getenv('GRAPHQL_SERVICE_URL')}/cars"
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url_graphql)
            return response.json()
        except Exception as e:
            return [] 