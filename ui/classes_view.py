
import customtkinter as ctk
from tkinter import messagebox
from models.classe import Classe


class ClassesView(ctk.CTkFrame):

    def __init__(self, parent, app, utilisateur):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.selection_id = None

        ctk.CTkLabel(
            self, text="Gestion des classes",
            font=ctk.CTkFont(size=24, weight="bold")
        ).pack(anchor="w", pady=15)

        self.nom = ctk.CTkEntry(
            self, placeholder_text="Nom de la classe"
        )
        self.nom.pack(fill="x", pady=5)

        self.specialite = ctk.CTkEntry(
            self, placeholder_text="Spécialité"
        )
        self.specialite.pack(fill="x", pady=5)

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
            self, label_text="Classes disponibles"
        )
        self.liste.pack(fill="both", expand=True)

        self.actualiser()

    def actualiser(self):
        for w in self.liste.winfo_children():
            w.destroy()

        self.selection_id = None

        for classe in self.app.classes.lister():
            ligne = ctk.CTkFrame(self.liste)
            ligne.pack(fill="x", pady=4)

            ctk.CTkLabel(
                ligne,
                text=f"{classe.nom} - {classe.specialite}"
            ).pack(side="left", padx=10)

            ctk.CTkButton(
                ligne,
                text="Sélectionner",
                command=lambda c=classe: self.selectionner(c)
            ).pack(side="right", padx=5)

    def selectionner(self, classe):
        self.selection_id = classe.id
        self.nom.delete(0, "end")
        self.nom.insert(0, classe.nom)
        self.specialite.delete(0, "end")
        self.specialite.insert(0, classe.specialite)

    def ajouter(self):
        try:
            classe = Classe(
                self.nom.get(), self.specialite.get()
            )
            self.app.classes.ajouter(classe)
            messagebox.showinfo("Succès", "Classe ajoutée.")
            self.actualiser()
        except Exception as e:
            messagebox.showerror("Erreur", str(e))

    def modifier(self):
        if self.selection_id is None:
            messagebox.showwarning("Attention", "Sélectionnez une classe.")
            return

        try:
            classe = Classe(
                self.nom.get(),
                self.specialite.get(),
                self.selection_id
            )
            self.app.classes.modifier(classe)
            messagebox.showinfo("Succès", "Classe modifiée.")
            self.actualiser()
        except Exception as e:
            messagebox.showerror("Erreur", str(e))

    def supprimer(self):
        if self.selection_id is None:
            messagebox.showwarning("Attention", "Sélectionnez une classe.")
            return

        if messagebox.askyesno("Confirmation", "Supprimer cette classe ?"):
            try:
                self.app.classes.supprimer(self.selection_id)
                messagebox.showinfo("Succès", "Classe supprimée.")
                self.actualiser()
            except Exception as e:
                messagebox.showerror(
                    "Erreur",
                    "Impossible de supprimer cette classe. "
                    "Vérifiez qu'elle ne contient aucun étudiant."
                )
