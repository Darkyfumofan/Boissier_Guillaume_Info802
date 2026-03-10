import httpx
import os

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
OSRM_URL = "http://router.project-osrm.org/route/v1/driving/"

async def get_coordinates(city_name: str):
    params = {"q": city_name, "format": "json", "limit": 1}
    headers = {'User-Agent': 'MonAppPlanningVoyage/1.0'}
    
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(NOMINATIM_URL, params=params, headers=headers)
        data = response.json()
        if not data:
            raise Exception(f"Ville non trouvée : {city_name}")
        return float(data[0]["lon"]), float(data[0]["lat"])

async def get_route(coords: list):
    """
    Prend une liste de coordonnées [[lon1, lat1], [lon2, lat2], ...]
    et retourne l'itinéraire passant par tous ces points.
    """
    # On transforme la liste [[lon, lat], [lon, lat]] en chaîne "lon,lat;lon,lat"
    coords_str = ";".join([f"{c[0]},{c[1]}" for c in coords])
    url = f"{OSRM_URL}{coords_str}?overview=full&geometries=geojson"
    
    headers = {'User-Agent': 'MonAppPlanningVoyage/1.0'}
    
    async with httpx.AsyncClient(timeout=30.0, headers=headers) as client:
        response = await client.get(url)
        response.raise_for_status()
        data = response.json()
        
        if "routes" not in data or not data["routes"]:
            raise Exception("Impossible de calculer l'itinéraire avec étapes")
            
        route = data["routes"][0]
        return {
            "distance": route["distance"], 
            "geometry": route["geometry"],
            "duration": route["duration"]
        }