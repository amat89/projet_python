import hashlib
import hmac
import os

from models.utilisateur import Utilisateur
from utils.validators import ValidationError, valider_non_vide, valider_choix

ROLES = ("admin", "enseignant", "responsable")
ITERATIONS = 200_000


class AuthService:
    """Gestion des utilisateurs : mots de passe hachés (PBKDF2 + sel)."""

    def __init__(self, database):
        self.db = database

    @staticmethod
    def _hasher(mot_de_passe, sel=None):
        sel = sel or os.urandom(16)
        h = hashlib.pbkdf2_hmac("sha256", mot_de_passe.encode("utf-8"), sel, ITERATIONS)
        return f"{sel.hex()}${h.hex()}"

    @staticmethod
    def _verifier(mot_de_passe, stocke):
        sel_hex, hash_hex = stocke.split("$")
        h = hashlib.pbkdf2_hmac("sha256", mot_de_passe.encode("utf-8"),
                                bytes.fromhex(sel_hex), ITERATIONS)
        return hmac.compare_digest(h.hex(), hash_hex)

    def creer_utilisateur(self, login, mot_de_passe, role):
        login = valider_non_vide(login, "identifiant")
        if len(mot_de_passe) < 6:
            raise ValidationError("Le mot de passe doit contenir au moins 6 caractères.")
        valider_choix(role, ROLES, "rôle")
        with self.db.get_connection() as conn:
            conn.execute(
                "INSERT INTO utilisateur (login, mot_de_passe_hash, role) VALUES (?, ?, ?)",
                (login, self._hasher(mot_de_passe), role),
            )

    def authentifier(self, login, mot_de_passe):
        """Retourne un Utilisateur si les identifiants sont corrects, sinon None."""
        with self.db.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM utilisateur WHERE login=?", (login.strip(),)
            ).fetchone()
        if row and self._verifier(mot_de_passe, row["mot_de_passe_hash"]):
            return Utilisateur(row["login"], row["role"], row["id"])
        return None

    def initialiser_utilisateurs_defaut(self):
        """Crée trois comptes de démonstration si la table est vide."""
        with self.db.get_connection() as conn:
            nombre = conn.execute("SELECT COUNT(*) FROM utilisateur").fetchone()[0]
        if nombre == 0:
            self.creer_utilisateur("admin", "admin123", "admin")
            self.creer_utilisateur("prof", "prof123", "enseignant")
            self.creer_utilisateur("resp", "resp123", "responsable")