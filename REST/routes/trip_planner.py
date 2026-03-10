import logging
from routes.geo import get_coordinates, get_route
from routes.soap_client import calculer_temps_et_cout
from routes.energy import recuperer_bornes_trajet

async def planifier_voyage(depart: str, arrivee: str, autonomie_km: int):
    try:
        # 1. Coordonnées de départ et d'arrivée
        lon_start, lat_start = await get_coordinates(depart)
        lon_end, lat_end = await get_coordinates(arrivee)
        
        # 2. PREMIER CALCUL : Itinéraire direct pour analyser le trajet
        logging.info("Calcul de l'itinéraire théorique...")
        premiere_route = await get_route([[lon_start, lat_start], [lon_end, lat_end]])
        coords_initiales = premiere_route["geometry"]["coordinates"]
        dist_initiale_km = premiere_route["distance"] / 1000

        # 3. RECHERCHE DES BORNES (Logique de simulation batterie)
        logging.info(f"Analyse de l'autonomie sur {dist_initiale_km} km...")
        bornes = await recuperer_bornes_trajet(coords_initiales, autonomie_km, dist_initiale_km)

        # 4. DEUXIÈME CALCUL : Recalcul avec détours par les bornes
        geometrie_finale = coords_initiales
        distance_finale_km = dist_initiale_km
        
        if bornes:
            logging.info(f"Recalcul de l'itinéraire via {len(bornes)} bornes...")
            # On construit la liste des points de passage : Départ -> Bornes -> Arrivée
            waypoints = [[lon_start, lat_start]]
            for b in bornes:
                waypoints.append([b['lon'], b['lat']])
            waypoints.append([lon_end, lat_end])
            
            # On appelle OSRM avec toutes les étapes
            route_avec_detours = await get_route(waypoints)
            
            distance_finale_km = route_avec_detours["distance"] / 1000
            geometrie_finale = route_avec_detours["geometry"]["coordinates"]
            logging.info(f"Nouvelle distance avec détours : {distance_finale_km} km")

        # 5. CALCUL SOAP (Basé sur la distance RÉELLE avec détours)
        temps_total, cout_total = calculer_temps_et_cout(distance_finale_km, autonomie_km)

        return {
            "status": "success",
            "distance_totale_km": round(distance_finale_km, 1),
            "temps_total_min": temps_total,
            "cout_total_euros": round(float(cout_total), 2),
            "nombre_arrets_prevus": len(bornes),
            "arrets_proposes": bornes, 
            "trajet_geometry": geometrie_finale # La ligne Leaflet suivra les bornes
        }

    except Exception as e:
        logging.error(f"Erreur Planification : {str(e)}")
        return {"status": "error", "message": str(e)}