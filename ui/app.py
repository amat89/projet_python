
import customtkinter as ctk

from database.connection import Database

from services.auth_service import AuthService
from services.classe_service import ClasseService
from services.etudiant_service import EtudiantService
from services.matiere_service import MatiereService
from services.note_service import NoteService

from ui.login_view import LoginView
from ui.main_view import MainView


class App(ctk.CTk):

    def __init__(self):
        super().__init__()

        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self.title("Student Performance Analyzer")
        self.geometry("1100x700")
        self.minsize(900, 600)

        self.db = Database()
        self.db.initialiser()

        self.auth = AuthService(self.db)
        self.auth.initialiser_utilisateurs_defaut()

        self.classes = ClasseService(self.db)
        self.etudiants = EtudiantService(self.db)
        self.matieres = MatiereService(self.db)
        self.notes = NoteService(self.db)

        self.vue_courante = None

        self.afficher_login()

    def changer_vue(self, vue):
        if self.vue_courante is not None:
            self.vue_courante.destroy()

        self.vue_courante = vue
        vue.pack(fill="both", expand=True)

    def afficher_login(self):
        self.changer_vue(
            LoginView(
                self,
                self.auth,
                self.afficher_principal
            )
        )

    def afficher_principal(self, utilisateur):
        self.changer_vue(
            MainView(
                self,
                self,
                utilisateur,
                self.afficher_login
            )
        )
