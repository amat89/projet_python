import customtkinter as ctk

from services.analyse_service import AnalyseService


class DashboardView(ctk.CTkFrame):

    def __init__(self, parent, app, utilisateur):
        super().__init__(parent, fg_color="transparent")

        self.app = app
        self.utilisateur = utilisateur

        ctk.CTkLabel(
            self,
            text="Tableau de bord",
            font=ctk.CTkFont(size=26, weight="bold")
        ).pack(anchor="w", pady=20)

        ctk.CTkButton(
            self,
            text="Actualiser les statistiques",
            command=self.actualiser
        ).pack(anchor="e", pady=5)

        self.cartes = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        self.cartes.pack(fill="x", pady=15)

        self.zone_classement = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        self.zone_classement.pack(fill="both", expand=True)

        self.actualiser()

    def actualiser(self):
        analyse = AnalyseService(self.app.db)
        stats = analyse.statistiques_generales()

        # Effacer les anciennes cartes
        for widget in self.cartes.winfo_children():
            widget.destroy()

        donnees = [
            ("Étudiants", stats["effectif"]),
            ("Moyenne générale", stats["moyenne_generale"]),
            ("Meilleure moyenne", stats["meilleure_moyenne"]),
            ("Taux de réussite", f'{stats["reussite"]}%')
        ]

        for titre, valeur in donnees:
            carte = ctk.CTkFrame(
                self.cartes,
                corner_radius=12
            )
            carte.pack(
                side="left",
                fill="both",
                expand=True,
                padx=5,
                pady=5
            )

            ctk.CTkLabel(
                carte,
                text=titre,
                text_color="gray"
            ).pack(pady=(15, 5))

            ctk.CTkLabel(
                carte,
                text=str(valeur),
                font=ctk.CTkFont(size=25, weight="bold")
            ).pack(pady=(5, 15))

        # Effacer l'ancien classement
        for widget in self.zone_classement.winfo_children():
            widget.destroy()

        ctk.CTkLabel(
            self.zone_classement,
            text="Top 5 des étudiants",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(anchor="w", pady=15)

        classement = analyse.classement()

        if classement.empty:
            ctk.CTkLabel(
                self.zone_classement,
                text="Aucun classement disponible."
            ).pack(anchor="w", padx=15, pady=5)
            return

        for _, ligne in classement.head(5).iterrows():
            ctk.CTkLabel(
                self.zone_classement,
                text=(
                    f'{int(ligne["rang"])}. '
                    f'{ligne["prenom"]} {ligne["nom"]} '
                    f'({ligne["classe"]}) : {ligne["moyenne"]}/20'
                )
            ).pack(anchor="w", padx=15, pady=5)