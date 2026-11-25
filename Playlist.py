import pandas as pd
from Collection import CollectionMusicale
class Playlist:
    #Besoin d'une collection pour faire la playlist
    def __init__(self, collection):
        self.collection = collection

    def filtrer_date(self, ecoutes, date):
        return [ecoute for ecoute in ecoutes if ecoute.date_heure.normalize() >=date]
    
    def filtrer_artiste(self, ecoutes, nom_artiste):
        return [ecoute for ecoute in ecoutes if ecoute.chanson.artiste.nom.lower() == nom_artiste.lower()]
    
    def filtrer_moment(self, ecoutes, moment):
        if moment == "Matin": 
            return[ecoute for ecoute in ecoutes if 0 <= ecoute.heure() < 8]
        if moment == "Midi": 
            return[ecoute for ecoute in ecoutes if 8 <= ecoute.heure() < 16]
        if moment == "Soir": 
            return[ecoute for ecoute in ecoutes if 16 <= ecoute.heure() < 24]
        
    def creer_dataframe(self, chansons):
        artistes = [chanson.artiste for chanson in chansons]
        dataframe = pd.DataFrame({
            'Chansons' : [chanson.titre for chanson in chansons],
            'Artistes' : [artiste.nom for artiste in artistes]
        })
        return dataframe

    def enlever_doublons(self, chansons, nombre_chansons):
        pas_doublons = []
        for chanson in chansons:
            if chanson not in pas_doublons:
                pas_doublons.append(chanson)
            if len(pas_doublons) == nombre_chansons:
                break
        return pas_doublons
    