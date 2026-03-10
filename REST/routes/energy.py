import httpx
from math import radians, cos, sin, asin, sqrt

# URL de l'API OpenDataSoft (utilisée par ton ami)
ODS_URL = "https://odre.opendatasoft.com/api/records/1.0/search/"

def haversine(lon1, lat1, lon2, lat2):
    lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])
    dlon, dlat = lon2 - lon1, lat2 - lat1 
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    return 2 * asin(sqrt(a)) * 6371

async def recuperer_bornes_trajet(path_coords, autonomie_km, distance_totale_km):
    bornes_trouvees = []
    dist_cumulee = 0
    dist_depuis_recharge = 0
    seuil_recharge = autonomie_km * 0.8
    
    # On limite le nombre de requêtes pour éviter le timeout
    # On ne cherche une borne que tous les X points pour économiser les appels
    async with httpx.AsyncClient(timeout=5.0) as client:
        for i in range(1, len(path_coords), 5): # On saute des points pour aller plus vite
            prev, curr = path_coords[i-1], path_coords[i]
            step_dist = haversine(prev[0], prev[1], curr[0], curr[1])
            dist_cumulee += step_dist
            dist_depuis_recharge += step_dist

            if dist_depuis_recharge >= seuil_recharge:
                lat, lon = curr[1], curr[0]
                params = {
                    "dataset": "bornes-irve",
                    "rows": 1,
                    "geofilter.distance": f"{lat},{lon},20000"
                }
                
                try:
                    resp = await client.get(ODS_URL, params=params)
                    if resp.status_code == 200:
                        data = resp.json()
                        if data.get("records"):
                            rec = data["records"][0]
                            f = rec["fields"]
                            bornes_trouvees.append({
                                "nom": f.get("nom_station", "Borne IRVE"),
                                "adresse": f.get("adresse_station", "N/A"),
                                "puissance": f.get("puissance_nominale", "?"),
                                "lon": rec["geometry"]["coordinates"][0],
                                "lat": rec["geometry"]["coordinates"][1]
                            })
                            dist_depuis_recharge = 0 
                except Exception as e:
                    logging.error(f"Erreur ODS: {e}")
                    continue
    return bornes_trouvees