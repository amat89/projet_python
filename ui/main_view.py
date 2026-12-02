
import customtkinter as ctk

from ui.dashboard_view import DashboardView
from ui.etudiants_view import EtudiantsView
from ui.classes_view import ClassesView
from ui.matieres_view import MatieresView
from ui.notes_view import NotesView
from ui.analyse_view import AnalyseView
from ui.difficultes_view import DifficultesView
from ui.rapports_view import RapportsView


LIBELLES_ROLES = {
    "admin": "Administrateur",
    "enseignant": "Enseignant",
    "responsable": "Responsable pédagogique"
}


class MainView(ctk.CTkFrame):

    def __init__(self, parent, app, utilisateur, on_deconnexion):
        super().__init__(parent, fg_color="transparent")

        self.app = app
        self.utilisateur = utilisateur
        self.vue = None
        self.boutons = {}

        sidebar = ctk.CTkFrame(self, width=210, corner_radius=0)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        ctk.CTkLabel(
            sidebar,
            text="STUDENT\nPERFORMANCE",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(pady=(25, 10))

        ctk.CTkLabel(
            sidebar,
            text=(
                f"{utilisateur.login}\n"
                f"{LIBELLES_ROLES[utilisateur.role]}"
            ),
            text_color="gray"
        ).pack(pady=(0, 20))

        self.zone = ctk.CTkFrame(
            self, fg_color="transparent"
        )
        self.zone.pack(
            side="left", fill="both", expand=True
        )

        self.menu = [
            ("Tableau de bord", DashboardView),
            ("Étudiants", EtudiantsView),
            ("Classes", ClassesView),
            ("Matières", MatieresView),
            ("Notes", NotesView),
            ("Analyses", AnalyseView),
            ("Difficultés", DifficultesView),
            ("Rapports", RapportsView)
        ]

        for nom, vue_class in self.menu:
            bouton = ctk.CTkButton(
                sidebar,
                text=nom,
                anchor="w",
                command=lambda n=nom, v=vue_class: self.afficher(n, v)
            )

            bouton.pack(fill="x", padx=12, pady=4)
            self.boutons[nom] = bouton

        ctk.CTkButton(
            sidebar,
            text="Déconnexion",
            fg_color="#c0392b",
            hover_color="#962d22",
            command=on_deconnexion
        ).pack(side="bottom", fill="x", padx=12, pady=20)

        self.afficher(*self.menu[0])

    def afficher(self, nom, vue_class):
        if self.vue is not None:
            self.vue.destroy()

        for titre, bouton in self.boutons.items():
            couleur = "#1F6AA5" if titre == nom else "gray30"
            bouton.configure(fg_color=couleur)

        self.vue = vue_class(
            self.zone,
            self.app,
            self.utilisateur
        )

        self.vue.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )
