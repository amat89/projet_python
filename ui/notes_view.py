import customtkinter as ctk
from tkinter import messagebox

from models.note import Note


class NotesView(ctk.CTkFrame):

    def __init__(self, parent, app, utilisateur):
        super().__init__(parent, fg_color="transparent")

        self.app = app
        self.utilisateur = utilisateur
        self.selection_id = None

        ctk.CTkLabel(
            self,
            text="Gestion des notes",
            font=ctk.CTkFont(size=24, weight="bold")
        ).pack(anchor="w", pady=15)

        self.etudiant_map = {}
        self.matiere_map = {}

        self.etudiant = ctk.CTkOptionMenu(self, values=["Aucun étudiant"])
        self.etudiant.pack(fill="x", pady=5)

        self.matiere = ctk.CTkOptionMenu(self, values=["Aucune matière"])
        self.matiere.pack(fill="x", pady=5)

        self.type_eval = ctk.CTkOptionMenu(
            self,
            values=["devoir", "examen", "tp"]
        )
        self.type_eval.pack(fill="x", pady=5)

        self.valeur = ctk.CTkEntry(
            self,
            placeholder_text="Note sur 20"
        )
        self.valeur.pack(fill="x", pady=5)

        self.semestre = ctk.CTkOptionMenu(
            self,
            values=["1", "2"]
        )
        self.semestre.pack(fill="x", pady=5)

        self.label_selection = ctk.CTkLabel(
            self,
            text="Aucune note sélectionnée",
            text_color="gray"
        )
        self.label_selection.pack(anchor="w", pady=5)

        actions = ctk.CTkFrame(self)
        actions.pack(fill="x", pady=10)

        ctk.CTkButton(
            actions,
            text="Ajouter",
            command=self.ajouter
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            actions,
            text="Modifier",
            command=self.modifier
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            actions,
            text="Supprimer",
            fg_color="#c0392b",
            hover_color="#962d22",
            command=self.supprimer
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            actions,
            text="Actualiser les listes",
            command=self.actualiser
        ).pack(side="left", padx=5)

        self.liste = ctk.CTkScrollableFrame(
            self,
            label_text="Notes enregistrées"
        )
        self.liste.pack(fill="both", expand=True)

        self.actualiser()

    # Charger les étudiants et les matières
    def charger_options(self):
        etudiants = self.app.etudiants.lister()
        matieres = self.app.matieres.lister()

        self.etudiant_map = {
            f"{e.id} - {e.nom_complet()}": e.id
            for e in etudiants
        }

        self.matiere_map = {
            f"{m.id} - {m.nom}": m.id
            for m in matieres
        }

        noms_etudiants = list(self.etudiant_map.keys()) or [
            "Aucun étudiant"
        ]
        noms_matieres = list(self.matiere_map.keys()) or [
            "Aucune matière"
        ]

        self.etudiant.configure(values=noms_etudiants)
        self.matiere.configure(values=noms_matieres)

        if self.etudiant.get() not in self.etudiant_map:
            self.etudiant.set(noms_etudiants[0])

        if self.matiere.get() not in self.matiere_map:
            self.matiere.set(noms_matieres[0])

    # Afficher les notes
    def actualiser(self):
        self.charger_options()

        for widget in self.liste.winfo_children():
            widget.destroy()

        self.selection_id = None
        self.label_selection.configure(
            text="Aucune note sélectionnée",
            text_color="gray"
        )

        with self.app.db.get_connection() as conn:
            rows = conn.execute("""
                SELECT n.id, n.etudiant_id, n.matiere_id,
                       e.nom, e.prenom,
                       m.nom AS matiere,
                       n.type_evaluation,
                       n.valeur,
                       n.semestre
                FROM note n
                JOIN etudiant e ON e.id = n.etudiant_id
                JOIN matiere m ON m.id = n.matiere_id
                ORDER BY n.id DESC
            """).fetchall()

        if not rows:
            ctk.CTkLabel(
                self.liste,
                text="Aucune note enregistrée."
            ).pack(pady=15)
            return

        for r in rows:
            ligne = ctk.CTkFrame(self.liste)
            ligne.pack(fill="x", pady=3)

            texte = (
                f"ID {r['id']} | "
                f"{r['nom']} {r['prenom']} | "
                f"{r['matiere']} | "
                f"{r['type_evaluation']} | "
                f"{r['valeur']}/20 | "
                f"S{r['semestre']}"
            )

            ctk.CTkLabel(
                ligne,
                text=texte
            ).pack(side="left", padx=8)

            ctk.CTkButton(
                ligne,
                text="Sélectionner",
                command=lambda identifiant=r["id"]:
                    self.selectionner(identifiant)
            ).pack(side="right", padx=5)

    # Sélectionner une note
    def selectionner(self, note_id):
        self.charger_options()

        with self.app.db.get_connection() as conn:
            r = conn.execute(
                "SELECT * FROM note WHERE id = ?",
                (note_id,)
            ).fetchone()

        if r is None:
            messagebox.showerror("Erreur", "Cette note n'existe plus.")
            self.actualiser()
            return

        self.selection_id = r["id"]

        for nom, identifiant in self.etudiant_map.items():
            if identifiant == r["etudiant_id"]:
                self.etudiant.set(nom)
                break

        for nom, identifiant in self.matiere_map.items():
            if identifiant == r["matiere_id"]:
                self.matiere.set(nom)
                break

        self.type_eval.set(r["type_evaluation"])

        self.valeur.delete(0, "end")
        self.valeur.insert(0, str(r["valeur"]))

        self.semestre.set(str(r["semestre"]))

        self.label_selection.configure(
            text=f"Note sélectionnée : ID {self.selection_id}",
            text_color="#2ecc71"
        )

    # Lire les champs du formulaire
    def lire_formulaire(self):
        if not self.etudiant_map:
            raise ValueError("Aucun étudiant disponible.")

        if not self.matiere_map:
            raise ValueError("Aucune matière disponible.")

        nom_etudiant = self.etudiant.get()
        nom_matiere = self.matiere.get()

        if nom_etudiant not in self.etudiant_map:
            raise ValueError("Sélectionnez un étudiant valide.")

        if nom_matiere not in self.matiere_map:
            raise ValueError("Sélectionnez une matière valide.")

        try:
            valeur = float(self.valeur.get())
        except ValueError:
            raise ValueError("La note doit être un nombre.")

        if not 0 <= valeur <= 20:
            raise ValueError("La note doit être comprise entre 0 et 20.")

        return Note(
            self.etudiant_map[nom_etudiant],
            self.matiere_map[nom_matiere],
            self.type_eval.get(),
            valeur,
            int(self.semestre.get()),
            id=self.selection_id
        )

    # Ajouter une note
    def ajouter(self):
        try:
            note = self.lire_formulaire()
            note.id = None

            self.app.notes.ajouter(note)

            messagebox.showinfo(
                "Succès",
                "Note ajoutée avec succès."
            )

            self.valeur.delete(0, "end")
            self.actualiser()

        except Exception as e:
            messagebox.showerror("Erreur", str(e))

    # Modifier une note
    def modifier(self):
        if self.selection_id is None:
            messagebox.showwarning(
                "Attention",
                "Cliquez d'abord sur Sélectionner à côté de la note."
            )
            return

        try:
            note = self.lire_formulaire()
            note.id = self.selection_id

            self.app.notes.modifier(note)

            messagebox.showinfo(
                "Succès",
                "Note modifiée avec succès."
            )

            self.actualiser()

        except Exception as e:
            messagebox.showerror("Erreur", str(e))

    # Supprimer une note
    def supprimer(self):
        if self.selection_id is None:
            messagebox.showwarning(
                "Attention",
                "Cliquez d'abord sur Sélectionner à côté de la note."
            )
            return

        confirmation = messagebox.askyesno(
            "Confirmation",
            f"Voulez-vous supprimer la note ID {self.selection_id} ?"
        )

        if not confirmation:
            return

        try:
            self.app.notes.supprimer(self.selection_id)

            messagebox.showinfo(
                "Succès",
                "Note supprimée avec succès."
            )

            self.valeur.delete(0, "end")
            self.actualiser()

        except Exception as e:
            messagebox.showerror("Erreur", str(e))