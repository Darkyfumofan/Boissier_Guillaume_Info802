import math
from spyne.application import Application
from spyne.service import ServiceBase
from spyne import rpc, Integer, Float
from spyne.server.wsgi import WsgiApplication
from spyne.protocol.soap import Soap11

class VoitureSoap(ServiceBase):
    @rpc(Integer, Integer, Integer, Integer, _returns=Integer)
    def calcul_temps(self, distance, autonomie, chargement_min, vitesse):
        if autonomie <= 0 or vitesse <= 0: return 0
        
        # On considère qu'on recharge quand il reste 20% de batterie (sécurité)
        autonomie_reelle = autonomie * 0.8
        temps_roulage_min = (distance / vitesse) * 60
        
        # Nombre d'arrêts basé sur l'autonomie de sécurité
        nb_arrets = max(0, math.ceil(distance / autonomie_reelle) - 1)
        return int(temps_roulage_min + (nb_arrets * chargement_min))

    @rpc(Integer, Integer, Integer, Float, _returns=Float)
    def calcul_cout(self, distance, autonomie, chargement_min, prix_recharge):
        if autonomie <= 0: return 0.0
        
        autonomie_reelle = autonomie * 0.8
        nb_arrets = max(0, math.ceil(distance / autonomie_reelle) - 1)
        
        # On estime le coût par recharge effectuée
        return round(float(nb_arrets * prix_recharge), 2)

application = Application([VoitureSoap], 'spyne.voiture.soap',
                          in_protocol=Soap11(validator='lxml'),
                          out_protocol=Soap11())
wsgi_app = WsgiApplication(application)