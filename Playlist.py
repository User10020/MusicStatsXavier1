import pandas as pd
from Collection import CollectionMusicale
#Classe qui s'occupe de traiter les données de la playlist. Tout ce qui consiste à manipuler la playlist est ici.
class Playlist:
    def __init__(self, collection): 
        self.collection = collection #collection possède toutes les écoutes lues dans le csv, nécessaire pour compter_ecoutes.

    #Les 3 filtres reçoivent une liste d'écoutes et retournent une liste plus courte.
    #Le but est d'éliminer toutes les écoutes qui ne correspondent pas aux critères.

    #Garde les écoutes faites à partir d'une certaine date, celle-ci est incluse.
    def filtrer_date(self, ecoutes, date):  
        return [ecoute for ecoute in ecoutes if ecoute.date_heure >=date]  #Pas besoin de normalize(), car l'heure de la date reçue en paramètre est minuit.
    
    #Garde seulement les écoutes de l'artiste choisi. lower() met les deux noms en minuscules.
    #Cela permet d'ignorer les majuscules entrées par l'utilisateur. mUsE va pouvoir trouver muse.
    def filtrer_artiste(self, ecoutes, nom_artiste):
        return [ecoute for ecoute in ecoutes if ecoute.chanson.artiste.nom.lower() == nom_artiste.lower()]
    #Garde seulement les écoutes selon l'heure de l'écoute.
    #J'ai choisi la séparation des moments afin qu'une journée soit séparée en 3 moments égaux en taille.
    #Elle prend en paramètre moment, qui contient la valeur choisie par l'utilisateur dans le menu déroulant optionmenu.
    def filtrer_moment(self, ecoutes, moment):
        if moment == "Matin": 
            return[ecoute for ecoute in ecoutes if 0 <= ecoute.heure() < 8]
        if moment == "Midi": 
            return[ecoute for ecoute in ecoutes if 8 <= ecoute.heure() < 16]
        if moment == "Soir": 
            return[ecoute for ecoute in ecoutes if 16 <= ecoute.heure() < 24]
    # Crée le dataframe qui contiendra la playlist dans PageGeneration et qui sera nécessaire à la création du tableau.
    # La liste de chansons possède tout ce qui est nécessaire pour le dataframe, soit les titres des chansons et les artistes de celles-ci.
    def creer_dataframe(self, chansons):
        artistes = [chanson.artiste for chanson in chansons]
        dataframe = pd.DataFrame({
            'Chansons' : [chanson.titre for chanson in chansons],
            'Artistes' : [artiste.nom for artiste in artistes]
        })
        return dataframe
    #Empêche à la playlist d'avoir plusieurs fois la même chanson.
    #Sans le break, la méthode fait à chaque fois la vérification avec le not in sur plusieurs dizaines de milliers de chansons et vu qu'elle passait à travers le csv en passant à chaque itération dans ceux-ci, cela revenait probablement à plusieurs millions de calculations. En gros, mon application a gelé mon ordinateur.
    def enlever_doublons(self, chansons, nombre_chansons):
        pas_doublons = []
        for chanson in chansons:
            if chanson not in pas_doublons:
                pas_doublons.append(chanson)
            if len(pas_doublons) == nombre_chansons:
                break
        return pas_doublons
    #Prend la liste de titres de la playlist et compte combien de fois chacun d'eux apparaît dans la liste complète des écoutes.
    #Le dictionnaire est d'abord rempli avec chaque titre à 0. Ça donne une valeur de départ pour compter,
    #et ça permet de garder seulement les écoutes des chansons de la playlist, les autres titres ne sont pas des clés.
    #Retourne un dictionnaire titre : nombre d'écoutes, ce qui permet à classer_chansons de remplir son propre dictionnaire de catégories.
    def compter_ecoutes(self, titres):
        compte = {}
        for titre in titres:
            compte[titre] = 0
        for ecoute in self.collection.ecoutes:
            if ecoute.chanson.titre in compte:
                compte[ecoute.chanson.titre] += 1
        return compte
    #Prend le compte fait par la méthode compter_écoutes et remplit les catégories de leur nombre d'écoutes. C'est ce dictionnaire qui permettra la création du graphique composition.
    def classer_chansons(self, compte):
            categories = {"Rarement écoutées" : 0, "Occasionnellement écoutées": 0, "Favorites" : 0}
            for nombre in compte.values():
                if nombre <= 3:
                    categories["Rarement écoutées"] += 1
                elif 3 < nombre <= 10:
                    categories["Occasionnellement écoutées"] += 1
                else:
                    categories["Favorites"] += 1
            return categories
    #Prend le compte et renvoit les 5 premières lignes du dataframe, contenant les 5 chansons avec le plus d'écoutes de la playlist.
    def top5(self, compte):
        return pd.Series(compte).sort_values(ascending=False).head(5)#plus grand au plus petit
    
    
