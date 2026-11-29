import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
from tkinter import filedialog
from GestionnaireCSV import GestionnaireCSV

class PageHabitudes(ctk.CTkFrame):
    jours = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]

    def __init__(self, master, analyseur):
        super().__init__(master)
        self.analyseur = analyseur
                
        # Derniers résultats affichés nécessaires pour l'exportation CSV
        self.nom_dernier = None
        self.stats_dernier = None
        self.matrice_dernier = None

        self.titre_page = ctk.CTkLabel(self, text="Habitudes d'écoute", font=("Arial", 24, "bold"))
        self.titre_page.pack(pady=(20, 5))

        # Rangée de contrôles en haut de la page
        self.frame_controles = ctk.CTkFrame(self)
        self.frame_controles.pack(fill="x", padx=20, pady=10)

        # Ne change pas alors pas besoin de self. 
        label_seuil = ctk.CTkLabel(self.frame_controles, text="Seuil de session")
        label_seuil.pack(side="left", padx=(15, 5))

        self.seuil = ctk.CTkOptionMenu(self.frame_controles, values=["15 min", "30 min", "60 min"])
        self.seuil.set("30 min")
        self.seuil.pack(side="left", padx=5)

        label_utilisateur = ctk.CTkLabel(self.frame_controles, text="Utilisateur")
        label_utilisateur.pack(side="left", padx=5)

        self.option_utilisateur = ctk.CTkOptionMenu(self.frame_controles, values=self.analyseur.liste_utilisateurs())
        self.option_utilisateur.pack(side="left", padx=5)

        label_comparer = ctk.CTkLabel(self.frame_controles, text="Comparer avec")
        label_comparer.pack(side="left", padx=(15, 5))

        self.option_comparer = ctk.CTkOptionMenu(self.frame_controles, values=["Aucun"] + self.analyseur.liste_utilisateurs())
        self.option_comparer.set("Aucun")  #Initiliase la valeur de départ à Aucun
        self.option_comparer.pack(side="left", padx=5)

        self.bouton_analyser = ctk.CTkButton(self.frame_controles, text="Analyser", command=self.analyser)
        self.bouton_analyser.pack(side="left", padx=5)

        self.bouton_exporter = ctk.CTkButton(self.frame_controles, text="Exporter CSV", command=self.exporter)
        self.bouton_exporter.pack(side="left", padx=5)


        # Message et cartes des statistiques de l'utilisateur
        self.label_message = ctk.CTkLabel(self, text="")
        self.label_message.pack()

        self.frame_cartes = ctk.CTkFrame(self, fg_color="transparent") # couleur transparent pour ne pas être visible
        self.frame_cartes.pack(fill="x", padx=15, pady=10)

        self.carte_sessions = self.creer_carte(self.frame_cartes, "Sessions")
        self.carte_duree_moy = self.creer_carte(self.frame_cartes, "Durée moyenne")
        self.carte_duree_max = self.creer_carte(self.frame_cartes, "Durée max")
        self.carte_chansons = self.creer_carte(self.frame_cartes, "Chansons / session")
        self.carte_jour = self.creer_carte(self.frame_cartes, "Jour favori")
        self.carte_heure = self.creer_carte(self.frame_cartes, "Heure de pointe")

        # Conteneur pour les carte-chaleur et graphique comparaison
        frame_graphiques = ctk.CTkFrame(self, fg_color="transparent")
        frame_graphiques.pack(fill="both", expand=True, padx=15, pady=10)

        # Gauche: carte de chaleur
        self.frame_heatmap = ctk.CTkFrame(frame_graphiques)
        self.frame_heatmap.pack(side="left", fill="both", expand=True, padx=5)

        self.fig_heatmap = plt.Figure(figsize=(8, 4), facecolor="#2b2b2b")
        self.canvas_heatmap = FigureCanvasTkAgg(self.fig_heatmap, master=self.frame_heatmap)
        self.canvas_heatmap.get_tk_widget().pack(fill="both", expand=True)

        # Droite: comparaison
        self.frame_comparaison = ctk.CTkFrame(frame_graphiques)
        self.frame_comparaison.pack(side="left", fill="both", padx=5)

        self.fig_comparaison = plt.Figure(figsize=(6, 4), facecolor="#2b2b2b")
        self.canvas_comparaison = FigureCanvasTkAgg(self.fig_comparaison, master=self.frame_comparaison)
        self.canvas_comparaison.get_tk_widget().pack(fill="both", expand=True)

        self.label_comparaison = ctk.CTkLabel(self.frame_comparaison, text="", justify="left")
        self.label_comparaison.pack(padx=10, pady=10)

        

    # Lance l'analyse de l'utilisateur choisi et met à jour toute la page
    def analyser(self):
        nom = self.option_utilisateur.get()
        nom_compare = self.option_comparer.get()

        # Applique le seuil choisi: 30 min en int 30
        seuil = int(self.seuil.get().split()[0])
        self.analyseur.seuil_minutes = seuil

        # Décide quelle analyse est nécessaire
        if nom_compare == "Aucun":
            stats = self.analyseur.statistiques(nom)
            self.effacer_comparaison()
        else:
            stats, stats_compare = self.analyseur.comparer(nom, nom_compare)
            self.dessiner_comparaison(nom, stats, nom_compare, stats_compare)

        self.afficher_statistiques(stats)

        matrice = self.analyseur.matrice_jour_heure(nom)
        self.dessiner_heatmap(matrice, nom)

        # Mémorise ce qui est affiché pour pouvoir l'exporter
        self.nom_dernier = nom
        self.stats_dernier = stats
        self.matrice_dernier = matrice

    # Dessine la carte de chaleur jour x heure de l'utilisateur
    def dessiner_heatmap(self, matrice, nom):
        # Efface l'ancien graphique et sa barre de couleur
        self.fig_heatmap.clear()
        ax = self.fig_heatmap.add_subplot()

        image = ax.imshow(matrice, aspect="auto")

        # Axe vertical = un jour par ligne
        ax.set_yticks(range(7))
        ax.set_yticklabels(["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"])

        # Axe horizontal =  une étiquette toutes les 3 heures
        ax.set_xticks(range(0, 24, 3))
        ax.set_xticklabels([f"{h}h" for h in range(0, 24, 3)])

        ax.set_title(f"Habitudes d'écoute de {nom} (UTC)", color="white", fontsize=18)
        ax.set_xlabel("Heure (UTC)", color="white", fontsize=16)
        ax.tick_params(colors="white", labelsize=14)

        barre = self.fig_heatmap.colorbar(image, ax=ax)
        barre.set_label("Écoutes moyennes par semaine", color="white", fontsize=15)
        barre.ax.tick_params(colors="white", labelsize=13)

        # Affiche le nouveau graphique dans la page
        self.canvas_heatmap.draw()

    # Crée une carte, titre avec valeur
    def creer_carte(self, parent, titre):
        carte = ctk.CTkFrame(parent)
        carte.pack(side="left", fill="x", expand=True, padx=5)

        label_titre = ctk.CTkLabel(carte, text=titre, text_color="gray")
        label_titre.pack(pady=(10, 0))

        label_valeur = ctk.CTkLabel(carte, text="–", font=("Arial", 22, "bold"))
        label_valeur.pack(pady=(0, 10))

        # Retourne le label de la valeur pour pouvoir le changer plus tard
        return label_valeur

    # Met à jour les cartes avec les statistiques de l'utilisateur
    def afficher_statistiques(self, stats):
        if stats is None:
            self.label_message.configure(text="Aucune écoute pour cet utilisateur.")
            for carte in [self.carte_sessions, self.carte_duree_moy, self.carte_duree_max,
                          self.carte_chansons, self.carte_jour, self.carte_heure]:
                carte.configure(text="–")
            return

        self.label_message.configure(text="")
        self.carte_sessions.configure(text=str(stats["nb_sessions"]))
        self.carte_duree_moy.configure(text=f"{stats['duree_moy']:.0f} min")
        self.carte_duree_max.configure(text=f"{stats['duree_max']:.0f} min")
        self.carte_chansons.configure(text=f"{stats['chansons_par_session']:.1f}")
        self.carte_jour.configure(text=self.jours[stats["jour_favori"]])
        self.carte_heure.configure(text=f"{stats['heure_pointe']} h UTC")

    # Vide la zone de comparaison quand aucun utilisateur n'est choisi
    def effacer_comparaison(self):
        self.fig_comparaison.clear()
        self.canvas_comparaison.draw()
        self.label_comparaison.configure(text="Choisissez un utilisateur\nà comparer.")


    # Dessine trois graphiques à barres comparant les deux utilisateurs
    def dessiner_comparaison(self, nom_a, stats_a, nom_b, stats_b):
        self.fig_comparaison.clear()

        # Vérifie si un des utilisateurs à aucune écoute
        if stats_a is None or stats_b is None:
            self.canvas_comparaison.draw()
            self.label_comparaison.configure(text="Comparaison impossible :\nun utilisateur n'a aucune écoute.")
            return

        # Chaque mesure a son propre graphique car leurs échelles sont très différentes
        mesures = [("nb_sessions", "Sessions"),
                   ("duree_moy", "Durée moy. (min)"),
                   ("chansons_par_session", "Chansons / session")]

        for i in range(len(mesures)):
            cle = mesures[i][0]
            titre = mesures[i][1]

            ax = self.fig_comparaison.add_subplot(1, 3, i + 1) # Graphique i + 1 dans une rangée de 3
            ax.set_facecolor("#2b2b2b")
            barres = ax.bar([0, 1], [stats_a[cle], stats_b[cle]], color=["blue", "orange"])

            ax.set_title(titre, color="white", fontsize=14, x=0.4)  # x=0.4, un peu à gauche du centre
            ax.set_xticks([])
            ax.tick_params(colors="white", labelsize=13)
            for bord in ax.spines.values():
                bord.set_visible(False)

        # Légende, quelle couleur correspond à quel utilisateur
        self.fig_comparaison.legend([barres[0], barres[1]], [nom_a, nom_b], loc="lower center", ncol=2,
                                    frameon=False, labelcolor="white", fontsize=14)
        self.fig_comparaison.tight_layout(rect=[0, 0.1, 1, 1])
        self.canvas_comparaison.draw()

        # Les statistiques qui doivent etre en texte
        texte = self.resume(nom_a, stats_a) + "\n\n" + self.resume(nom_b, stats_b)
        self.label_comparaison.configure(text=texte)


    # Résumé texte des statistiques d'un utilisateur
    def resume(self, nom, stats):
        return (f"{nom}\n"
                f"  Jour favori : {self.jours[stats['jour_favori']]}\n"
                f"  Heure de pointe : {stats['heure_pointe']} h UTC\n"
                f"  Plus longue session : {stats['duree_max']:.0f} min")


    # Exporte les statistiques et la matrice affichées dans deux fichiers CSV
    def exporter(self):
        # Rien n'a encore été analysé
        if self.stats_dernier is None:
            self.label_message.configure(text="Analysez d'abord un utilisateur avant d'exporter.")
            return

        chemin = filedialog.asksaveasfilename(
            title="Exporter les habitudes",
            defaultextension=".csv",
            filetypes=[("Fichiers CSV", "*.csv")],
            initialfile=f"habitudes_{self.nom_dernier}.csv")

        # Chaîne vide si l'utilisateur a annulé
        if chemin == "":
            return

        
        base = chemin[:-4]
        chemin_stats = base + "_stats.csv"
        chemin_matrice = base + "_matrice.csv"

        gestionnaire = GestionnaireCSV()
        reussi = gestionnaire.exporter_habitudes(chemin_stats, self.stats_dernier,
                                                 chemin_matrice, self.matrice_dernier)

        if reussi:
            self.label_message.configure(text="Export réussi : " + chemin_stats + " et " + chemin_matrice)
        else:
            self.label_message.configure(text="L'exportation a échoué (fichier ouvert dans Excel ?).")