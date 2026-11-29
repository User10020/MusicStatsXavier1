import customtkinter as ctk
import tkinter as tk
from tkinter import ttk
import pandas as pd
import random
from Playlist import Playlist

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from tkinter import filedialog


class PageGeneration(ctk.CTkFrame):
    def __init__(self, master, collection):
        super().__init__(master)
        self.master = master
        self.collection = collection
        self.playlist = Playlist(collection)
        self.optienmenu_var = ctk.StringVar(value="Matin")
        self.dataframe = None# n'existe que lorsque generation playlist est appelée
        self.zone_du_graph = None #Comme dataframe
        self.zone_du_graph2 = None
        self.create_widgets()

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

        self.message_label = ctk.CTkLabel(self,text="")
        self.message_label.grid(row=1,column=2, columnspan = 2, padx=20, pady=10, sticky="ns")

        self.message_label_nombre_chansons = ctk.CTkLabel(self,text="")
        self.message_label_nombre_chansons.grid(row=7,column=0,padx=20,pady=(10,10), sticky="sw")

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

    def remplir_tableau(self, dataframe):
        #Enlever les anciennes lignes du tableau
        for ligne in self.tableau.get_children():# get children donne toutes les lignes du tableau 
            self.tableau.delete(ligne)
        #Inserer les nouvelles lignes
        for i in range(len(dataframe)):
            self.tableau.insert("",tk.END, values=(dataframe["Chansons"][i], dataframe["Artistes"][i]))#tuple valeurs(chanson de ligne x, artiste de ligne x)
        self.message_label_nombre_chansons.configure(text=f"{len(dataframe)} chansons affichées sur {len(self.dataframe)} chansons dans la playlist")

    def generation_playlist(self):     
        self.effacer_resultats()   
        nombre_chansons = self.lire_nombre_chansons()
        if nombre_chansons is None:
            return

        ecoutes = self.collection.ecoutes

        if self.check_var_date.get() == 1:
            text_date = self.lire_date()
            if text_date is None:
                return
            ecoutes = self.playlist.filtrer_date(ecoutes, text_date)

        if self.check_var_artiste.get() == 1:
            text_artiste = self.entry_artiste.get()
            if text_artiste =="":
                self.message_label.configure(text="Entrez le nom d'un artiste")
                return
            
            ecoutes = self.playlist.filtrer_artiste(ecoutes, text_artiste)
        if self.check_var_moment.get() == 1:
            moment = self.optionmenu.get()
            ecoutes = self.playlist.filtrer_moment(ecoutes, moment)
        
        if len(ecoutes) == 0:
            self.message_label.configure(text="Aucune chanson ne correspond aux filtres que vous avez choisis")
            return
        
        self.message_label.configure(text="")
        chansons = [ecoute.chanson for ecoute in ecoutes]
        random.shuffle(chansons)
        chansons = self.playlist.enlever_doublons(chansons, nombre_chansons)
        self.dataframe = self.playlist.creer_dataframe(chansons)

        titres = [chanson.titre for chanson in chansons]
        self.afficher_resultats(titres)
       
        

        

    def afficher_playlist_complete(self):
        if self.dataframe is None:
            self.message_label.configure(text="Veuillez d'abord afficher la playlist")
            return
        self.remplir_tableau(self.dataframe)

    

    def figure_graph_tarte_composition(self, categories):
        clefs  = []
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
    
    
    
    def figure_graph_barres_top5(self, top5):
        fig = plt.figure(figsize=(4.5,3))
        noms = [str(titre)[:15] for titre in top5.index]# certains titres sont des chiffres, donc str()
        plt.bar(noms, top5.values)
        plt.title("Vos 5 chansons préférées")
        plt.xlabel("Chanson")
        plt.ylabel("Nombre d'écoutes")
        plt.xticks(horizontalalignment="right", rotation=45)
        plt.tight_layout()
        return fig
    
    def afficher_graphiques(self, compte):
        categories = self.playlist.classer_chansons(compte)

        if self.zone_du_graph is not None:
            self.zone_du_graph.get_tk_widget().destroy()
            self.zone_du_graph = None

        fig = self.figure_graph_tarte_composition(categories)
        self.zone_du_graph = FigureCanvasTkAgg(fig, master=self)
        self.zone_du_graph.draw()
        plt.close(fig)
        self.zone_du_graph.get_tk_widget().grid(row=9,column=0,pady=(10,10))

        if self.zone_du_graph2 is not None:
            self.zone_du_graph2.get_tk_widget().destroy()
            self.zone_du_graph2 = None

        top5 = self.playlist.top5(compte)

        fig = self.figure_graph_barres_top5(top5)
        self.zone_du_graph2 = FigureCanvasTkAgg(fig, master= self)
        self.zone_du_graph2.draw()
        plt.close(fig)
        self.zone_du_graph2.get_tk_widget().grid(row=1, column=2,rowspan=6,padx = (20,20), pady =(10,10))

    def lire_nombre_chansons(self):
        try:
            nombre_chansons = int(self.entry_nb_chansons.get())
        except ValueError:
            self.message_label.configure(text = "Veuillez entrer un nombre de chansons.")
            return None
        if nombre_chansons > 500 or nombre_chansons <=0:
            self.message_label.configure(text="Le nombre de chansons va de 1 à 500.")
            return None
        return nombre_chansons
    
    def lire_date(self):
        text_date = self.entry_date.get()
        if text_date == "":
            self.message_label.configure(text="Veuillez entrer une date.")
            return None
                    
        try:
            date = pd.to_datetime(text_date, format="%Y-%m-%d")
        except ValueError:
            self.message_label.configure(text="Veuillez entrer la date au format AAAA-MM-JJ.")
            return None
        return date

    def exporter_playlist(self):
        if self.dataframe is None:
            self.message_label.configure(text="Veuillez d'abord générer une playlist.")
            return
        chemin = filedialog.asksaveasfilename(
            parent = self,
            defaultextension=".csv",
            initialfile="Playlist.csv",
            filetypes=[("Fichiers CSV","*.csv")],
        )
        if not chemin:
            return
        try:
            self.ecrire_csv(chemin)
        except OSError:
            self.message_label.configure(text="Impossible d'exporter la playlist.")
            return
        self.message_label.configure(text ="Votre playlist a été exportée avec succès !")

    def ecrire_csv(self, chemin):
        self.dataframe.to_csv(chemin, index=False)

    def importer_playlist(self):
        chemin = filedialog.askopenfilename(
            parent=self,
            filetypes=[("Fichiers CSV","*.csv")]
        )
        if not chemin:
            return
        self.effacer_resultats()
        try:
            self.dataframe = self.lire_csv(chemin)
        except (ValueError, OSError) as erreur:
            self.message_label.configure(text=str(erreur))
            return

        self.afficher_resultats(list(self.dataframe["Chansons"]))
        self.message_label.configure(text="Votre playlist a été importée avec succès !")
        
        

    def lire_csv(self, chemin):
        dataframe = pd.read_csv(chemin)
        requis = {"Chansons","Artistes"}
        if not requis.issubset(dataframe.columns):
            raise ValueError("Ce fichier n'est pas une playlist faite par MusicStats.")
        return dataframe

    def effacer_resultats(self):
        self.dataframe = None

        for ligne in self.tableau.get_children():
            self.tableau.delete(ligne)

        if self.zone_du_graph is not None:
            self.zone_du_graph.get_tk_widget().destroy()
            self.zone_du_graph = None

        if self.zone_du_graph2 is not None:
            self.zone_du_graph2.get_tk_widget().destroy()
            self.zone_du_graph2 = None
        self.message_label_nombre_chansons.configure(text="")

    def afficher_resultats(self, titres):
        self.remplir_tableau(self.dataframe.head(20))
        compte = self.playlist.compter_ecoutes(titres)
        self.afficher_graphiques(compte)