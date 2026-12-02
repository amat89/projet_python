import customtkinter as ctk

from ui.etudiants_view import EtudiantsView

LIBELLES_ROLES = {
    "admin": "Administrateur",
    "enseignant": "Enseignant",
    "responsable": "Responsable pédagogique",
}
COULEUR_ACTIF = ("#3B8ED0", "#1F6AA5")
COULEUR_INACTIF = ("gray70", "gray30")


class MainView(ctk.CTkFrame):
    """Menu latéral + zone de contenu qui change selon le bouton choisi."""

    def __init__(self, parent, app, utilisateur, on_deconnexion):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.utilisateur = utilisateur

        # ----- barre latérale -----
        sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        ctk.CTkLabel(sidebar, text="Performance\nAnalyzer",
                     font=ctk.CTkFont(size=18, weight="bold")).pack(pady=(25, 5))
        ctk.CTkLabel(sidebar, text=f"{utilisateur.login}\n{LIBELLES_ROLES[utilisateur.role]}",
                     text_color="gray").pack(pady=(0, 25))

        # ----- zone de contenu -----
        self.zone = ctk.CTkFrame(self, fg_color="transparent")
        self.zone.pack(side="left", fill="both", expand=True)

        # menu : (libellé, fonction qui construit la vue)
        self.menu = [
            ("Étudiants", lambda: EtudiantsView(self.zone, app, utilisateur)),
        ]
        self.boutons = {}
        for libelle, fabrique in self.menu:
            bouton = ctk.CTkButton(
                sidebar, text=libelle, anchor="w",
                command=lambda l=libelle, f=fabrique: self.afficher(l, f),
            )
            bouton.pack(fill="x", padx=15, pady=4)
            self.boutons[libelle] = bouton

        ctk.CTkButton(sidebar, text="Déconnexion", fg_color="#c0392b", hover_color="#962d22",
                      command=on_deconnexion).pack(side="bottom", fill="x", padx=15, pady=20)

        self.vue = None
        self.afficher(*self.menu[0])

    def afficher(self, libelle, fabrique):
        if self.vue is not None:
            self.vue.destroy()
        for nom, bouton in self.boutons.items():
            bouton.configure(fg_color=COULEUR_ACTIF if nom == libelle else COULEUR_INACTIF)
        self.vue = fabrique()
        self.vue.pack(fill="both", expand=True, padx=20, pady=20)