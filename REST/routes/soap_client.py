import os
import logging
from zeep import Client

# URL du WSDL (ex: http://votre-app-soap.azurewebsites.net/?wsdl)
SOAP_URL = os.getenv("SOAP_URL")

def calculer_temps_et_cout(distance, autonomie):
    """
    Appelle le service SOAP pour obtenir le temps et le coût.
    Note : On garde ici la structure que tu m'as donnée avec calcul interne.
    """
    if not SOAP_URL:
        logging.error("L'URL du service SOAP n'est pas configurée.")
        return 0, 0
    
    try:
        # Initialisation du client SOAP (Zeep gère l'analyse du WSDL)
        client = Client(SOAP_URL)

        # 1. Calcul du TEMPS
        # Le service SOAP calcule le temps de conduite + temps de charge
        temps = client.service.calcul_temps(
            int(distance),      # Distance avec les détours bornes
            int(autonomie),     # Capacité batterie
            30,                 # Consommation moyenne (Wh/km ou autre unité SOAP)
            110                 # Vitesse moyenne (km/h)
        )

        # 2. Calcul du COÛT
        # Le service SOAP calcule le prix en fonction du nombre de recharges théoriques
        cout = client.service.calcul_cout(
            int(distance),
            int(autonomie),
            30,
            15.0                # Prix moyen d'une recharge en Euros
        )

        return temps, cout

    except Exception as e:
        logging.error(f"Erreur lors de l'appel SOAP : {e}")
        # Fallback : Calcul simple si le service SOAP est hors-ligne
        temps_estime = int((distance / 100) * 60) # 100km/h de moyenne
        cout_estime = (distance / autonomie) * 15
        return temps_estime, cout_estime