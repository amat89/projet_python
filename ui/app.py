import customtkinter as ctk

from database.connection import Database
from services.auth_service import AuthService
from services.classe_service import ClasseService
from services.etudiant_service import EtudiantService
from ui.login_view import LoginView
from ui.main_view import MainView


class App(ctk.CTk):
    """Fenêtre principale : crée les services et alterne connexion / application."""

    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        self.title("Student Performance Analyzer")
        self.geometry("1000x620")
        self.minsize(900, 560)

        # base de données et services (partagés par toutes les vues)
        self.db = Database()
        self.db.initialiser()
        self.auth = AuthService(self.db)
        self.auth.initialiser_utilisateurs_defaut()
        self.etudiants = EtudiantService(self.db)
        self.classes = ClasseService(self.db)

        self.vue_courante = None
        self.afficher_login()

    def _changer_vue(self, vue):
        if self.vue_courante is not None:
            self.vue_courante.destroy()
        self.vue_courante = vue
        vue.pack(fill="both", expand=True)

    def afficher_login(self):
        self._changer_vue(LoginView(self, self.auth, self.afficher_principal))

    def afficher_principal(self, utilisateur):
        self._changer_vue(MainView(self, self, utilisateur, self.afficher_login))