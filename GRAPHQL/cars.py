import httpx
import os
import logging
from fastapi import FastAPI

# ---------------------------
# Configuration du logger
# ---------------------------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ---------------------------
# Récupération des clés API
# ---------------------------
CHARGETRIP_URL = "https://api.chargetrip.io/graphql"
CHARGETRIP_CLIENT_ID = os.getenv("CHARGETRIP_CLIENT_ID")
CHARGETRIP_APP_ID = os.getenv("CHARGETRIP_APP_ID")

# Vérification des clés
if not CHARGETRIP_CLIENT_ID or not CHARGETRIP_APP_ID:
    logger.error(
        "⚠️ Clés d'API Chargetrip manquantes. "
        "Veuillez définir les variables d'environnement CHARGETRIP_CLIENT_ID et CHARGETRIP_APP_ID."
    )
    raise RuntimeError("Clés d'API manquantes")

# ---------------------------
# Headers sécurisés
# ---------------------------
HEADERS = {
    "Content-Type": "application/json",
    "X-Client-Id": CHARGETRIP_CLIENT_ID,
    "X-App-Id": CHARGETRIP_APP_ID,
}

# ---------------------------
# Requête GraphQL
# ---------------------------
QUERY = """
query {
  vehicleList(page: 0, size: 20) {
    id
    naming {
      make
      model
      version
    }
    range {
      chargetrip_range {
        best
        worst
      }
    }
    media {
      image {
        thumbnail_url
      }
    }
  }
}
"""

# ---------------------------
# Création de l'application FastAPI
# ---------------------------
app = FastAPI(title="Cars API")

# ---------------------------
# Endpoint de test
# ---------------------------
@app.get("/ping")
async def ping():
    return {"status": "ok"}

# ---------------------------
# Endpoint pour récupérer les véhicules
# ---------------------------
@app.get("/cars")
async def cars_list():
    async with httpx.AsyncClient(timeout=15.0) as client:
        try:
            response = await client.post(
                CHARGETRIP_URL,
                json={"query": QUERY},
                headers=HEADERS,
            )
            res_json = response.json()

            if "errors" in res_json:
                logger.error(f"⚠️ Erreur GraphQL : {res_json['errors']}")
                return []

            vehicles = res_json.get("data", {}).get("vehicleList", [])
            logger.info(f"✅ {len(vehicles)} véhicules chargés avec succès.")
            return vehicles

        except httpx.RequestError as e:
            logger.error(f"❌ Erreur réseau lors de l'appel GraphQL : {e}")
            return []
        except Exception as e:
            logger.error(f"❌ Erreur inattendue : {e}")
            return []