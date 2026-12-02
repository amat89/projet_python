
import customtkinter as ctk
from services.difficulte_service import DifficulteService


class DifficultesView(ctk.CTkFrame):

    def __init__(self, parent, app, utilisateur):
        super().__init__(parent, fg_color="transparent")

        self.app = app
        self.service = DifficulteService(app.db)

        ctk.CTkLabel(
            self,
            text="Étudiants en difficulté",
            font=ctk.CTkFont(size=25, weight="bold")
        ).pack(anchor="w", pady=15)

        self.semestre = ctk.CTkOptionMenu(
            self,
            values=["Tous", "1", "2"],
            command=lambda _: self.actualiser()
        )
        self.semestre.pack(anchor="w", pady=5)

        self.liste = ctk.CTkScrollableFrame(
            self, label_text="Étudiants concernés"
        )
        self.liste.pack(fill="both", expand=True, pady=10)

        self.actualiser()

    def actualiser(self):
        for widget in self.liste.winfo_children():
            widget.destroy()

        valeur = self.semestre.get()
        semestre = None if valeur == "Tous" else int(valeur)

        df = self.service.etudiants_en_difficulte(semestre)

        if df.empty:
            ctk.CTkLabel(
                self.liste,
                text="Aucun étudiant en difficulté."
            ).pack(pady=15)
            return

        for _, ligne in df.iterrows():
            carte = ctk.CTkFrame(self.liste)
            carte.pack(fill="x", padx=5, pady=5)

            nom = f'{ligne["prenom"]} {ligne["nom"]}'

            ctk.CTkLabel(
                carte,
                text=f'{nom} - {ligne["classe"]} - {ligne["moyenne"]}/20',
                font=ctk.CTkFont(weight="bold")
            ).pack(anchor="w", padx=10, pady=5)

            recommandations = self.service.recommandations(
                int(ligne["etudiant_id"])
            )

            for recommandation in recommandations:
                ctk.CTkLabel(
                    carte,
                    text="• " + recommandation,
                    text_color="gray"
                ).pack(anchor="w", padx=20, pady=2)
