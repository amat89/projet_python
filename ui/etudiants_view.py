
import customtkinter as ctk
from tkinter import messagebox

from models.etudiant import Etudiant
from utils.validators import ValidationError


class EtudiantsView(ctk.CTkFrame):

    def __init__(self, parent, app, utilisateur):
        super().__init__(parent, fg_color="transparent")

        self.app = app
        self.utilisateur = utilisateur
        self.selection_id = None

        ctk.CTkLabel(
            self,
            text="Gestion des étudiants",
            font=ctk.CTkFont(size=25, weight="bold")
        ).pack(anchor="w", pady=15)

        formulaire = ctk.CTkFrame(self)
        formulaire.pack(fill="x", pady=10)

        self.nom = ctk.CTkEntry(
            formulaire, placeholder_text="Nom"
        )
        self.nom.grid(row=0, column=0, padx=8, pady=10)

        self.prenom = ctk.CTkEntry(
            formulaire, placeholder_text="Prénom"
        )
        self.prenom.grid(row=0, column=1, padx=8, pady=10)

        self.email = ctk.CTkEntry(
            formulaire, placeholder_text="Email"
        )
        self.email.grid(row=0, column=2, padx=8, pady=10)

        classes = self.app.classes.lister()

        self.classe_map = {
            c.nom: c.id for c in classes
        }

        self.classe = ctk.CTkOptionMenu(
            formulaire,
            values=list(self.classe_map.keys()) or ["Aucune classe"]
        )
        self.classe.grid(row=0, column=3, padx=8, pady=10)

        ctk.CTkButton(
            formulaire,
            text="Ajouter",
            command=self.ajouter
        ).grid(row=1, column=0, padx=8, pady=10)

        ctk.CTkButton(
            formulaire,
            text="Modifier",
            command=self.modifier
        ).grid(row=1, column=1, padx=8, pady=10)

        ctk.CTkButton(
            formulaire,
            text="Supprimer",
            fg_color="#c0392b",
            command=self.supprimer
        ).grid(row=1, column=2, padx=8, pady=10)

        self.recherche = ctk.CTkEntry(
            self, placeholder_text="Rechercher un étudiant..."
        )
        self.recherche.pack(fill="x", pady=10)

        ctk.CTkButton(
            self,
            text="Rechercher",
            command=self.chercher
        ).pack(anchor="e")

        self.liste = ctk.CTkScrollableFrame(
            self, label_text="Liste des étudiants"
        )
        self.liste.pack(fill="both", expand=True, pady=10)

        self.actualiser()

    def actualiser(self):
        for widget in self.liste.winfo_children():
            widget.destroy()

        self.selection_id = None

        for etudiant in self.app.etudiants.lister():
            ligne = ctk.CTkFrame(self.liste)
            ligne.pack(fill="x", pady=3, padx=5)

            texte = (
                f"ID: {etudiant.id} | "
                f"{etudiant.nom_complet()} | "
                f"{etudiant.email or 'Sans email'}"
            )

            ctk.CTkLabel(
                ligne, text=texte
            ).pack(side="left", padx=10, pady=8)

            ctk.CTkButton(
                ligne,
                text="Sélectionner",
                width=100,
                command=lambda e=etudiant: self.selectionner(e)
            ).pack(side="right", padx=5)

    def selectionner(self, etudiant):
        self.selection_id = etudiant.id

        self.nom.delete(0, "end")
        self.nom.insert(0, etudiant.nom)

        self.prenom.delete(0, "end")
        self.prenom.insert(0, etudiant.prenom)

        self.email.delete(0, "end")
        self.email.insert(0, etudiant.email or "")

        for nom, identifiant in self.classe_map.items():
            if identifiant == etudiant.classe_id:
                self.classe.set(nom)
                break

    def lire_formulaire(self):
        if not self.classe_map:
            raise ValidationError("Ajoutez d'abord une classe.")

        nom_classe = self.classe.get()
        classe_id = self.classe_map.get(nom_classe)

        if classe_id is None:
            raise ValidationError("Classe invalide.")

        return Etudiant(
            nom=self.nom.get(),
            prenom=self.prenom.get(),
            email=self.email.get().strip() or None,
            classe_id=classe_id,
            id=self.selection_id
        )

    def ajouter(self):
        try:
            etudiant = self.lire_formulaire()
            etudiant.id = None
            self.app.etudiants.ajouter(etudiant)
            messagebox.showinfo("Succès", "Étudiant ajouté.")
            self.actualiser()
        except Exception as e:
            messagebox.showerror("Erreur", str(e))

    def modifier(self):
        if not self.selection_id:
            messagebox.showwarning(
                "Attention", "Sélectionnez un étudiant."
            )
            return

        try:
            etudiant = self.lire_formulaire()
            self.app.etudiants.modifier(etudiant)
            messagebox.showinfo("Succès", "Étudiant modifié.")
            self.actualiser()
        except Exception as e:
            messagebox.showerror("Erreur", str(e))

    def supprimer(self):
        if not self.selection_id:
            messagebox.showwarning(
                "Attention", "Sélectionnez un étudiant."
            )
            return

        if messagebox.askyesno(
            "Confirmation", "Supprimer cet étudiant ?"
        ):
            try:
                self.app.etudiants.supprimer(self.selection_id)
                messagebox.showinfo("Succès", "Étudiant supprimé.")
                self.actualiser()
            except Exception as e:
                messagebox.showerror("Erreur", str(e))

    def chercher(self):
        texte = self.recherche.get().strip()

        for widget in self.liste.winfo_children():
            widget.destroy()

        resultats = self.app.etudiants.rechercher(texte)

        for etudiant in resultats:
            ctk.CTkButton(
                self.liste,
                text=f"{etudiant.id} - {etudiant.nom_complet()}",
                command=lambda e=etudiant: self.selectionner(e)
            ).pack(fill="x", pady=3)

