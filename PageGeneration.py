import customtkinter as ctk
import tkinter as tk
from tkinter import ttk
import pandas as pd
import random
from Playlist import Playlist

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from tkinter import filedialog

#Page du générateur de playlist. Elle s'occupe de l'affichage :: les widgets, le tableau,
#les graphiques et des messages. Le traitement des données est fait par la classe Playlist.
class PageGeneration(ctk.CTkFrame):
    def __init__(self, master, collection): 
        super().__init__(master)
        self.master = master
        self.collection = collection    #Possède toutes les écoutes du CSV.
        self.playlist = Playlist(collection)        #Objet playlist car il contient les filtres et fait le traitement des données. 
        self.optienmenu_var = ctk.StringVar(value="Matin")
        #Ces 3 attributs valent None tant qu'aucune playlist n'a été générée ou importée.
        #On les crée dès le départ pour que les méthodes qui les vérifient ne plantent pas.
        self.dataframe = None   #vérif1 afficher_playlist_complete et exporter_playlist
        self.zone_du_graph = None   #verif effacer_resultat et afficher_graphique
        self.zone_du_graph2 = None  #verif effacer_resultat et afficher_graphique
        self.create_widgets()

    #Crée et place les widgets de la page: les choix, le tableau et les boutons.
    def create_widgets(self):
        #Titre de la page
        self.titre = ctk.CTkLabel(self, text = "Générateur de playlist", fg_color="transparent", font=("Arial", 30))
        self.titre.grid(row = 0, column=0, padx=20, pady=(20,10), sticky="nsew")
        #Inititalisation et placement de Entry nb chansons
        self.entry_nb_chansons = ctk.CTkEntry(self, placeholder_text="Entrez le nombre de chansons de la playlist", width=300)
        self.entry_nb_chansons.grid(row=1,column=0,padx=20,pady=10, sticky = "nsw")

        #Les 3 checkboxs filtrer... 
        #Variables
        self.check_var_date = ctk.IntVar(value=0)
        self.check_var_artiste = ctk.IntVar(value=0)
        self.check_var_moment = ctk.IntVar(value=0)
        #Checkbox
        self.checkbox_date = ctk.CTkCheckBox(self,text="Filtrer selon une date",variable=self.check_var_date)
        self.checkbox_artiste = ctk.CTkCheckBox(self,text="Filtrer selon un artiste",variable=self.check_var_artiste)
        self.checkbox_moment = ctk.CTkCheckBox(self, text = "Filtrer selon le moment de la journée",variable=self.check_var_moment)
        #Affichage
        self.checkbox_date.grid(row=2, column=0,padx=20,pady=10,sticky="nsw")
        self.checkbox_artiste.grid(row=3, column=0,padx=20,pady=10, sticky="nsw")
        self.checkbox_moment.grid(row=4, column=0,padx=20,pady=10,sticky = "nsw")


        #Initialisation entry date et artiste
        self.entry_date = ctk.CTkEntry(self, placeholder_text="Date (AAAA-MM-JJ)")
        self.entry_artiste = ctk.CTkEntry(self, placeholder_text="Entrez le nom de l'artiste", width=180)
        #Placement
        self.entry_date.grid(row = 2,column=1,pady=10,sticky="nsw")
        self.entry_artiste.grid(row = 3,column=1,pady=10,sticky="nsw")
        #Initialisation et affichage menu moment de la journee
        self.optionmenu = ctk.CTkOptionMenu(self, values=["Matin", "Midi", "Soir"], variable=self.optienmenu_var)
        self.optionmenu.grid(row=4, column=1,padx=20,pady=10,sticky="nsw")
        #Bouton afficher playlist
        self.bouton = ctk.CTkButton(self,text="Afficher la playlist", command=self.generation_playlist)
        self.bouton.grid(row=5,column=0,padx=20,pady=10,sticky = "ns") 
        #Pour afficher les messages d'erreur, réutilisation
        self.message_label = ctk.CTkLabel(self,text="")
        self.message_label.grid(row=1,column=2, columnspan = 2, padx=20, pady=10, sticky="ns")
        #Affiche le nombre de chansons visibles sur le total. Mis à jour dans remplir_tableau, donc pour tous les affichages : génération, playlist complète et importation.
        self.message_label_nombre_chansons = ctk.CTkLabel(self,text="")
        self.message_label_nombre_chansons.grid(row=7,column=0,padx=20,pady=(10,10), sticky="sw")
        #Tableau qui affiche la playlist. Le Treeview vient de tkinter.ttk, pas de tableau dans CustomTkinter
        self.tableau = ttk.Treeview(self, columns=("Chansons","Artistes"),show="headings") #show="headings" pour enlever la colonne vide
        self.tableau.heading("Chansons", text="Chansons")
        self.tableau.heading("Artistes", text="Artistes")
        self.tableau.grid(row=6,column=0,padx=20,pady=10, sticky = "n")

        self.bouton2 = ctk.CTkButton(self, text="Afficher la playlist complète", command=self.afficher_playlist_complete)
        self.bouton2.grid(row=8,column=0,columnspan=2,padx=20,pady=10,sticky="ns")

        self.bouton_exporter = ctk.CTkButton(self, text="Exporter la playlist en format CSV", command=self.exporter_playlist)
        self.bouton_exporter.grid(row=8,column=2, padx=(10,10),pady=(10,10),sticky="ew")

        self.bouton_importer = ctk.CTkButton(self, text="Importer une playlist en format CSV", command=self.importer_playlist)
        self.bouton_importer.grid(row=7, column=2,padx=(10,10),pady=(10,10),sticky="sew")
    #Vide l'ancien tableau et le remplit rempli avec les chansons reçues dans le dataframe
    #Il peut soit recevoir les 20 premières chansons ou moins, ou la playlist complète
    def remplir_tableau(self, dataframe):
        #Enlever les anciennes lignes du tableau
        for ligne in self.tableau.get_children():# get children donne toutes les lignes du tableau.
            self.tableau.delete(ligne)
        #Insérer les nouvelles lignes
        #Insert insère une ligne à la fois, donc boucle for.
        for i in range(len(dataframe)):
            # "" = pas de parent, tk.END = où on place la ligne
            #values = tuple(x, place dans colonne 1, y, place dans colonne2)
            self.tableau.insert("",tk.END, values=(dataframe["Chansons"][i], dataframe["Artistes"][i]))#values=(tuple(chanson de ligne x, artiste de ligne x))
        #dataframe contient la variable locale dataframe, elle qui contient les 20 premières ou moins, self.dataframe contient le dataframe complet.
        self.message_label_nombre_chansons.configure(text=f"{len(dataframe)} chansons affichées sur {len(self.dataframe)} chansons dans la playlist")
    #La méthode appelée par le bouton: afficher la playlist.
    #Elle lit les choix entrés par l'utilisateur, applique les filtres choisis par celui-ci, crée la playlist, affiche le résultat
    #Elle a été fragmentée en plusieurs méthodes plus petites
    def generation_playlist(self):  
        self.effacer_resultats()   #On efface l'ancienne playlist et les graphiques, très utile parce qu'il peut subtilement y avoir une erreur dans les choix de l'utilisateur et il pensera que sa playlist a marché, mais c'est juste l'ancienne qui restait dans le self.dataframe.
        nombre_chansons = self.lire_nombre_chansons()   #lire_nombre_chansons vérifie aussi la valeur entrée par l'utilisateur, à voir plus bas.
        if nombre_chansons is None: #Si l'utilisateur a mal écrit nombre, on sort. Le message d'erreur est déjà affiché dans lire_nombre_chansons
            return
        #ecoutes contient toute la liste d'écoutes du CSV.
        ecoutes = self.collection.ecoutes   #Avant les filtres, mais après la vérification de nombre_chanson parce que ça sert à rien de charger les écoutes si le nombre de chanson est incorrect.
        #On passe la liste d'écoutes au premier filtre, retourne la liste qui correspond aux critères, le but est que chaque filtre donne les bonnes écoutes au prochain filtre, ce qui permet de combiner les filtres que l'utilisateur a choisis.
        if self.check_var_date.get() == 1:
            text_date = self.lire_date()
            if text_date is None:   #date vide ou mal écrite, on sort.
                return
            ecoutes = self.playlist.filtrer_date(ecoutes, text_date)

        if self.check_var_artiste.get() == 1:
            text_artiste = self.entry_artiste.get()
            if text_artiste =="":
                self.message_label.configure(text="Veuillez entrer le nom d'un artiste")
                return
            
            ecoutes = self.playlist.filtrer_artiste(ecoutes, text_artiste)

        if self.check_var_moment.get() == 1:
            moment = self.optionmenu.get()
            ecoutes = self.playlist.filtrer_moment(ecoutes, moment)
        #S'il ne reste aucune écoute après les filtres, on sort.
        if len(ecoutes) == 0:
            self.message_label.configure(text="Aucune chanson ne correspond aux filtres choisis")
            return
        
        self.message_label.configure(text="")#On efface l'ancien message d'erreur s'il y en avait un.
        #On prend la chanson de chaque écoute qui reste,qu'on met dans une liste.
        chansons = [ecoute.chanson for ecoute in ecoutes]
        #On mélange, pour avoir des playlists différentes à chaque demande.
        random.shuffle(chansons)
        chansons = self.playlist.enlever_doublons(chansons, nombre_chansons)#Pour ne pas avoir une playlist avec plusieurs fois la même chanson.
        self.dataframe = self.playlist.creer_dataframe(chansons)

        titres = [chanson.titre for chanson in chansons]#On fait une liste des titres pour qu'on puisse utiliser afficher_resultat dans importer_playlist.
        #On donne les titres à afficher_resultats, qui remplit le tableau et crée les graphiques.
        self.afficher_resultats(titres)
       
        

        
    #Méthode appelée par le bouton afficher la playlist complète.
    #Montre toutes les chansons du tableau à la place de juste les 20 premières.
    def afficher_playlist_complete(self):
        if self.dataframe is None:#Si l'utilisateur n'a pas encore créé de playlist, on envoie le message d'erreur et on sort.
            self.message_label.configure(text="Veuillez d'abord afficher la playlist")
            return
        self.remplir_tableau(self.dataframe)    

    
    #Crée le graphique en tarte qui montre la composition de la playlist : rarement, occasionnellement, favorites.
    def figure_graph_tarte_composition(self, categories):
        clefs  = [] #On garde juste les catégories avec une valeur plus grande que 0. Sinon, les étiquettes s'empilent et font un bug d'affichage.
        valeurs = []    
        for nom in categories:
            if categories[nom] > 0:
                clefs.append(nom)
                valeurs.append(categories[nom])

        fig = plt.figure(figsize=(4.5,3))
        plt.pie(valeurs, labels=clefs, autopct="%1.0f%%")
        plt.title("Composition de la playlist")
        plt.tight_layout()
        return fig
    
    
    #Crée le graphique en barres des 5 chansons les plus écoutées de la playlist.
    #Elle reçoit top5, qui est une Series (titre : nombre d'écoutes), déjà triée.
    def figure_graph_barres_top5(self, top5):
        fig = plt.figure(figsize=(4.5,3))
        #str() au cas où un titre serait lu comme un nombre, et [:15] coupe les titres trop longs pour l'affichage, sans ça les titres trop longs déformaient le bas du graphique.
        noms = [str(titre)[:15] for titre in top5.index]# certains titres sont des chiffres, donc str().
        plt.bar(noms, top5.values)
        plt.title("Vos 5 chansons préférées")
        plt.xlabel("Chanson")
        plt.ylabel("Nombre d'écoutes")
        plt.xticks(horizontalalignment="right", rotation=45) #Incline les titres pour qu'il n'y ait pas de chevauchement entre les noms de chansons.
        plt.tight_layout()
        return fig
    #Elle est appelée par afficher_resultat et elle affiche les deux graphiques.
    #Elle reçoit un dictionnaire contenant (titre : nombre de fois que cette chanson est écoutée dans le CSV)
    def afficher_graphiques(self, compte):
        #On fait la division des catégories grâce au barème écrit dans la classe playlist.
        categories = self.playlist.classer_chansons(compte)

        if self.zone_du_graph is not None:
            self.zone_du_graph.get_tk_widget().destroy()  #Important, supprimer l'ancien graphique dans la page s'il y en a un parce que sinon au bout de la génération de plusieurs playlists, les graphiques s'empilent les uns par dessus les autres. 
            self.zone_du_graph = None #Bonne habitude                 

        fig = self.figure_graph_tarte_composition(categories)
        self.zone_du_graph = FigureCanvasTkAgg(fig, master=self)
        self.zone_du_graph.draw()
        #Le graphique est déjà dessiné donc plt.close, sinon plt.figure() stocke toutes les figures en mémoire tant que l'application est ouverte. 
        plt.close(fig)
        self.zone_du_graph.get_tk_widget().grid(row=9,column=0,pady=(10,10))

        if self.zone_du_graph2 is not None:
            self.zone_du_graph2.get_tk_widget().destroy()   #Important, supprimer l'ancien graphique dans la page s'il y en a un parce que sinon au bout de la génération de plusieurs playlists, les graphiques s'empilent les uns par dessus les autres.
            self.zone_du_graph2 = None  #Bonne habitude

        top5 = self.playlist.top5(compte)

        fig = self.figure_graph_barres_top5(top5)
        self.zone_du_graph2 = FigureCanvasTkAgg(fig, master= self)   
        self.zone_du_graph2.draw()
        plt.close(fig)
        self.zone_du_graph2.get_tk_widget().grid(row=1, column=2,rowspan=6,padx = (20,20), pady =(10,10))
    #Elle lit la valeur entrée par l'utilisateur, mais surtout elle gère les exceptions : nombre négatif, pas un nombre ou nombre trop grand.
    def lire_nombre_chansons(self):
        try:
            nombre_chansons = int(self.entry_nb_chansons.get()) #Transforme la string en int. Si ce n'est pas un nombre, on attrape la ValueError.
        except ValueError:
            self.message_label.configure(text = "Veuillez entrer un nombre de chansons.")#On affiche le message d'erreur et on sort.
            return None
        if nombre_chansons > 500 or nombre_chansons <=0:        #Le nombre peut toujours être trop petit ou trop grand, 500 est la limite choisie.
            self.message_label.configure(text="Le nombre de chansons va de 1 à 500.")#On affiche le message d'erreur et on sort.
            return None
        return nombre_chansons  #Retourne un nombre qui respecte les conditions.
    #Elle lit la valeur entrée par l'utilisateur, mais comme lire_nombre_chansons elle gère les exceptions : pas d'entrée de date et les mauvais formats de dates.
    def lire_date(self):
        text_date = self.entry_date.get()
        if text_date == "": #L'utilisateur n'a pas entré de date, mais a sélectionné l'option : filtrer selon la date.
            self.message_label.configure(text="Veuillez entrer une date.")  #On affiche le message d'erreur et on sort.
            return None
                    
        try:
            date = pd.to_datetime(text_date, format="%Y-%m-%d") #On vérifie si le format de la date entrée par l'utilisateur est dans le bon format, sinon afficher le message d'erreur et on sort.
        except ValueError:
            self.message_label.configure(text="Veuillez entrer la date au format AAAA-MM-JJ.")
            return None
        return date
    #Méthode appelée par le bouton : Exporter la playlist en format CSV.
    #Demande à l'utilisateur où enregistrer la playlist et écrit la playlist dans le CSV.
    def exporter_playlist(self):
        if self.dataframe is None:  #On gère le cas où l'utilisateur n'a pas encore généré de playlist.
            self.message_label.configure(text="Veuillez d'abord générer une playlist.") #On affiche message d'erreur et on sort.
            return
        # On ouvre la fenêtre Windows : Enregistrer sous, et récupère le chemin choisi.
        chemin = filedialog.asksaveasfilename(
            parent = self,
            defaultextension=".csv",    #Ajoute extension .csv au cas où l'utilisateur oublie.
            initialfile="Playlist.csv",     #Nom que je propose pour la playlist, par défaut.
            filetypes=[("Fichiers CSV","*.csv")],
        )
        if not chemin:  #L'utilisateur annule l'exportation, on sort. 
            return
        try:
            self.ecrire_csv(chemin) #Écrit la playlist en CSV dans le chemin choisi.
        except OSError: #Impossible d'écrire dans le fichier. Message d'erreur et on sort.
            self.message_label.configure(text="Impossible d'exporter la playlist.")
            return
        self.message_label.configure(text ="Votre playlist a été exportée avec succès !")
    #Écrit le dataframe de la playlist dans un fichier CSV. 
    #index=False pour enlever la colonne des numéros des lignes.
    def ecrire_csv(self, chemin):
        self.dataframe.to_csv(chemin, index=False)
    #Méthode appelée par le bouton : Importer une playlist en format CSV.
    #Lit une playlist depuis un fichier CSV et l'affiche. L'affichage comprend le tableau et les deux graphiques. 
    def importer_playlist(self):
        chemin = filedialog.askopenfilename(
            parent=self,
            filetypes=[("Fichiers CSV","*.csv")]
        )
        if not chemin:  #L'utilisateur annule l'importation, on sort.
            return
        self.effacer_resultats()#On réinitialise les attributs de l'ancienne génération s'il y en avait une. 
        try:
            self.dataframe = self.lire_csv(chemin)  
        except (ValueError, OSError) as erreur: #S'il s'agit d'un mauvais fichier ou qu'il est impossible de lire le contenu.
            self.message_label.configure(text=str(erreur))  #On affiche le message d'erreur intercepté.
            return
        #On prend les titres du fichier importé pour afficher le tableau et les graphiques.
        self.afficher_resultats(list(self.dataframe["Chansons"]))
        self.message_label.configure(text="Votre playlist a été importée avec succès !")
        
        
     #Lit le fichier CSV et vérifie que c'est bien une playlist MusicStats avec les colonnes : Chansons et Artistes.
    def lire_csv(self, chemin):
        dataframe = pd.read_csv(chemin)
        requis = {"Chansons","Artistes"}
        if not requis.issubset(dataframe.columns):
            #raise ValueError si le fichier n'a pas les bonnes colonnes. importer_playlist attrapera l'erreur et écrira directement l'erreur.
            raise ValueError("Ce fichier n'est pas une playlist faite par MusicStats.")
        return dataframe
    #Vide la page, enlève la playlist, le tableau, les graphiques et le compteur de chansons affichées.
    #Elle est appelée au début de generation_playlist et de importer_playlist.
    def effacer_resultats(self):
        self.dataframe = None

        for ligne in self.tableau.get_children():   #On vide le tableau.
            self.tableau.delete(ligne)

        if self.zone_du_graph is not None:                  #On détruit l'ancienne tarte si elle existe.
            self.zone_du_graph.get_tk_widget().destroy()    
            self.zone_du_graph = None                       #Est nécessaire ici parce que 

        if self.zone_du_graph2 is not None:                 #On détruit l'ancien top5 s'il existe.
            self.zone_du_graph2.get_tk_widget().destroy()   
            self.zone_du_graph2 = None
        self.message_label_nombre_chansons.configure(text="")     # Efface le compteur de chansons.
    #Remplit le tableau avec la playlist et crée les deux graphiques.
    #Appelée après une génération et après une importation. 
    def afficher_resultats(self, titres):
        self.remplir_tableau(self.dataframe.head(20))   #On affiche les 20 premières chansons.
        compte = self.playlist.compter_ecoutes(titres)  #On compte les écoutes de chaque chanson dans le CSV.
        self.afficher_graphiques(compte)
