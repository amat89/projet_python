
import customtkinter as ctk
from tkinter import messagebox

from models.matiere import Matiere


class MatieresView(ctk.CTkFrame):

    def __init__(self, parent, app, utilisateur):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.selection_id = None

        ctk.CTkLabel(
            self,
            text="Gestion des matières",
            font=ctk.CTkFont(size=24, weight="bold")
        ).pack(anchor="w", pady=15)

        self.nom = ctk.CTkEntry(
            self, placeholder_text="Nom de la matière"
        )
        self.nom.pack(fill="x", pady=5)

        self.coefficient = ctk.CTkEntry(
            self, placeholder_text="Coefficient"
        )
        self.coefficient.pack(fill="x", pady=5)

        actions = ctk.CTkFrame(self)
        actions.pack(fill="x", pady=10)

        ctk.CTkButton(
            actions, text="Ajouter", command=self.ajouter
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            actions, text="Modifier", command=self.modifier
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            actions, text="Supprimer",
            fg_color="#c0392b", command=self.supprimer
        ).pack(side="left", padx=5)

        self.liste = ctk.CTkScrollableFrame(
            self, label_text="Liste des matières"
        )
        self.liste.pack(fill="both", expand=True)

        self.actualiser()

    def actualiser(self):
        for w in self.liste.winfo_children():
            w.destroy()

        self.selection_id = None

        for matiere in self.app.matieres.lister():
            ligne = ctk.CTkFrame(self.liste)
            ligne.pack(fill="x", pady=4)

            ctk.CTkLabel(
                ligne,
                text=f"{matiere.nom} | Coefficient : {matiere.coefficient}"
            ).pack(side="left", padx=10)

            ctk.CTkButton(
                ligne,
                text="Sélectionner",
                command=lambda m=matiere: self.selectionner(m)
            ).pack(side="right", padx=5)

    def selectionner(self, matiere):
        self.selection_id = matiere.id

        self.nom.delete(0, "end")
        self.nom.insert(0, matiere.nom)

        self.coefficient.delete(0, "end")
        self.coefficient.insert(0, str(matiere.coefficient))

    def ajouter(self):
        try:
            matiere = Matiere(
                self.nom.get(), self.coefficient.get()
            )
            self.app.matieres.ajouter(matiere)
            messagebox.showinfo("Succès", "Matière ajoutée.")
            self.actualiser()
        except Exception as e:
            messagebox.showerror("Erreur", str(e))

    def modifier(self):
        if self.selection_id is None:
            messagebox.showwarning("Attention", "Sélectionnez une matière.")
            return

        try:
            matiere = Matiere(
                self.nom.get(),
                self.coefficient.get(),
                self.selection_id
            )
            self.app.matieres.modifier(matiere)
            messagebox.showinfo("Succès", "Matière modifiée.")
            self.actualiser()
        except Exception as e:
            messagebox.showerror("Erreur", str(e))

    def supprimer(self):
        if self.selection_id is None:
            messagebox.showwarning("Attention", "Sélectionnez une matière.")
            return

        if messagebox.askyesno("Confirmation", "Supprimer cette matière ?"):
            try:
                self.app.matieres.supprimer(self.selection_id)
                messagebox.showinfo("Succès", "Matière supprimée.")
                self.actualiser()
            except Exception as e:
                messagebox.showerror(
                    "Erreur",
                    "Impossible de supprimer cette matière "
                    "car elle est peut-être utilisée dans des notes."
                )
