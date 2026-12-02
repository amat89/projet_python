
import customtkinter as ctk

from services.analyse_service import AnalyseService


class AnalyseView(ctk.CTkFrame):

    def __init__(self, parent, app, utilisateur):
        super().__init__(parent, fg_color="transparent")

        self.app = app
        self.analyse = AnalyseService(app.db)

        ctk.CTkLabel(
            self,
            text="Analyses et classements",
            font=ctk.CTkFont(size=25, weight="bold")
        ).pack(anchor="w", pady=15)

        self.semestre = ctk.CTkOptionMenu(
            self,
            values=["Tous", "1", "2"],
            command=lambda _: self.actualiser()
        )
        self.semestre.pack(anchor="w", pady=5)

        classes = [c.nom for c in app.classes.lister()]

        self.classe = ctk.CTkOptionMenu(
            self,
            values=["Toutes"] + classes,
            command=lambda _: self.actualiser()
        )
        self.classe.pack(anchor="w", pady=5)

        self.resultats = ctk.CTkScrollableFrame(
            self, label_text="Résultats"
        )
        self.resultats.pack(fill="both", expand=True, pady=15)

        self.actualiser()

    def actualiser(self):
        for widget in self.resultats.winfo_children():
            widget.destroy()

        semestre = self.semestre.get()
        classe = self.classe.get()

        semestre = None if semestre == "Tous" else int(semestre)
        classe = None if classe == "Toutes" else classe

        df = self.analyse.classement(classe, semestre)

        for _, ligne in df.iterrows():
            texte = (
                f'Rang {int(ligne["rang"])} | '
                f'{ligne["prenom"]} {ligne["nom"]} | '
                f'{ligne["classe"]} | '
                f'Moyenne : {ligne["moyenne"]}/20'
            )

            ctk.CTkLabel(
                self.resultats, text=texte
            ).pack(anchor="w", padx=10, pady=5)
