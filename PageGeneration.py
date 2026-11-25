import customtkinter as ctk
import tkinter as tk
from tkinter import ttk
import pandas as pd
import random
from Playlist import Playlist
from Collection import CollectionMusicale
class PageGeneration(ctk.CTkFrame):
    def __init__(self, master, collection):
        super().__init__(master)
        self.master = master
        self.collection = collection
        self.playlist = Playlist(collection)
        self.optienmenu_var = ctk.StringVar(value="Matin")
        self.dataframe = None# n'existe que lorsque generation playlist est appelée
        self.create_widgets()

    def create_widgets(self):
        #Titre de la page
        self.titre = ctk.CTkLabel(self, text = "Générateur de playlist", fg_color="transparent", font=("Arial", 30))
        self.grid_columnconfigure(0,weight= 0)
        self.grid_columnconfigure(1,weight=1)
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
        self.message_label.grid(row=1,column=3, columnspan = 2, padx=20, pady=10, sticky="ns")

        self.tableau = ttk.Treeview(self, columns=("Chansons","Artistes"),show="headings") #show="headings" pour enlever la colonne vide
        self.tableau.heading("Chansons", text="Chansons")
        self.tableau.heading("Artistes", text="Artistes")
        self.tableau.grid(row=6,column=0,padx=20,pady=10)

        self.bouton2 = ctk.CTkButton(self, text="Afficher la playlist complète", command=self.afficher_playlist_complete)
        self.bouton2.grid(row=7,column=0,padx=20,pady=10,sticky="ns")

    def remplir_tableau(self, dataframe):
        #Enlever les anciennes lignes du tableau
        for ligne in self.tableau.get_children():# get children donne toutes les lignes du tableau 
            self.tableau.delete(ligne)
        #Inserer les nouvelles lignes
        for i in range(len(dataframe)):
            self.tableau.insert("",tk.END, values=(dataframe["Chansons"][i], dataframe["Artistes"][i]))#tuple valeurs(chanson de ligne x, artiste de ligne x)
            

    def generation_playlist(self):        
        try:
            nombre_chansons = int(self.entry_nb_chansons.get())
        except ValueError:
            self.message_label.configure(text = "Veuillez entrer un nombre de chansons ")
            return
        if nombre_chansons > 200 or nombre_chansons <=0:
            self.message_label.configure(text="Le nombre de chansons va de 1 à 200")
            return 
        


        ecoutes = self.collection.ecoutes

        if self.check_var_date.get() == 1:
            text_date = self.entry_date.get()
            if text_date == "":
                self.message_label.configure(text="Vous devez entrer une date")
                return
            
            try:
                date = pd.to_datetime(text_date, format="%Y-%m-%d")
            except ValueError:
                self.message_label.configure(text="Veuillez entrer la date au format AAAA-MM-JJ.")
                return
            ecoutes = self.playlist.filtrer_date(ecoutes, date)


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

        self.remplir_tableau(self.dataframe.head(20))

    def afficher_playlist_complete(self):
        if self.dataframe is None:
            self.message_label.configure(text="Vous devez d'abord afficher la playlist")
            return
        self.remplir_tableau(self.dataframe)