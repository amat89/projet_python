import sqlite3
from tkinter import messagebox, ttk

import customtkinter as ctk

from models.etudiant import Etudiant
from utils.validators import ValidationError


class EtudiantsView(ctk.CTkFrame):
    """Gestion des étudiants : liste, recherche, ajout, modification, suppression."""

    def __init__(self, parent, app, utilisateur):
        super().__init__(parent, fg_color="transparent")
        self.service = app.etudiants
        self.classes = app.classes.lister()
        self.noms_classes = {c.id: c.nom for c in self.classes}
        self.ids_classes = {c.nom: c.id for c in self.classes}
        self.peut_modifier = utilisateur.role == "admin"
        self.selection_id = None

        ctk.CTkLabel(self, text="Gestion des étudiants",
                     font=ctk.CTkFont(size=22, weight="bold")).pack(anchor="w")

        self._construire_recherche()
        self._construire_tableau()
        if self.peut_modifier:
            self._construire_formulaire()
        else:
            ctk.CTkLabel(self, text="Lecture seule : seul l'administrateur peut modifier les étudiants.",
                         text_color="gray").pack(anchor="w", pady=(10, 0))
        self.charger()

    # ---------- construction de l'écran ----------
    def _construire_recherche(self):
        barre = ctk.CTkFrame(self, fg_color="transparent")
        barre.pack(fill="x", pady=(12, 8))
        self.entry_recherche = ctk.CTkEntry(
            barre, placeholder_text="Rechercher par identifiant ou nom...", width=320)
        self.entry_recherche.pack(side="left")
        self.entry_recherche.bind("<Return>", lambda e: self.rechercher())
        ctk.CTkButton(barre, text="Rechercher", width=100,
                      command=self.rechercher).pack(side="left", padx=8)
        ctk.CTkButton(barre, text="Tout afficher", width=100, fg_color="gray50",
                      command=self.afficher_tout).pack(side="left")

    def _construire_tableau(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", rowheight=26, font=("Segoe UI", 10),
                        background="white", fieldbackground="white")
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#dfe6ee")

        cadre = ctk.CTkFrame(self)
        cadre.pack(fill="both", expand=True)

        colonnes = ("id", "nom", "prenom", "email", "classe")
        titres = {"id": "ID", "nom": "Nom", "prenom": "Prénom", "email": "E-mail", "classe": "Classe"}
        largeurs = {"id": 50, "nom": 140, "prenom": 140, "email": 260, "classe": 90}

        self.tableau = ttk.Treeview(cadre, columns=colonnes, show="headings",
                                    height=10, selectmode="browse")
        for col in colonnes:
            self.tableau.heading(col, text=titres[col])
            self.tableau.column(col, width=largeurs[col], anchor="w")

        defilement = ttk.Scrollbar(cadre, orient="vertical", command=self.tableau.yview)
        self.tableau.configure(yscrollcommand=defilement.set)
        defilement.pack(side="right", fill="y", pady=8, padx=(0, 8))
        self.tableau.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=8)
        self.tableau.bind("<<TreeviewSelect>>", self.on_selection)

    def _construire_formulaire(self):
        formulaire = ctk.CTkFrame(self)
        formulaire.pack(fill="x", pady=(12, 0))

        self.entry_nom = ctk.CTkEntry(formulaire, placeholder_text="Nom", width=150)
        self.entry_prenom = ctk.CTkEntry(formulaire, placeholder_text="Prénom", width=150)
        self.entry_email = ctk.CTkEntry(formulaire, placeholder_text="E-mail", width=230)
        self.combo_classe = ctk.CTkComboBox(formulaire, values=list(self.ids_classes) or [""],
                                            width=110, state="readonly")
        for i, champ in enumerate((self.entry_nom, self.entry_prenom, self.entry_email, self.combo_classe)):
            champ.grid(row=0, column=i, padx=8, pady=(12, 6))

        boutons = ctk.CTkFrame(formulaire, fg_color="transparent")
        boutons.grid(row=1, column=0, columnspan=4, sticky="w", padx=8, pady=(0, 12))
        ctk.CTkButton(boutons, text="Ajouter", width=100, command=self.ajouter).pack(side="left", padx=(0, 8))
        ctk.CTkButton(boutons, text="Modifier", width=100, command=self.modifier).pack(side="left", padx=(0, 8))
        ctk.CTkButton(boutons, text="Supprimer", width=100, fg_color="#c0392b", hover_color="#962d22",
                      command=self.supprimer).pack(side="left", padx=(0, 8))
        ctk.CTkButton(boutons, text="Vider", width=100, fg_color="gray50",
                      command=self.vider_formulaire).pack(side="left")

    # ---------- affichage des données ----------
    def charger(self, etudiants=None):
        if etudiants is None:
            etudiants = self.service.lister()
        self.tableau.delete(*self.tableau.get_children())
        for e in etudiants:
            self.tableau.insert("", "end", iid=str(e.id), values=(
                e.id, e.nom, e.prenom, e.email or "", self.noms_classes.get(e.classe_id, "")))
        self.vider_formulaire()

    def afficher_tout(self):
        self.entry_recherche.delete(0, "end")
        self.charger()

    def rechercher(self):
        texte = self.entry_recherche.get().strip()
        self.charger(self.service.rechercher(texte) if texte else None)

    # ---------- formulaire ----------
    def vider_formulaire(self):
        self.selection_id = None
        if self.tableau.selection():
            self.tableau.selection_remove(self.tableau.selection())
        if not self.peut_modifier:
            return
        for champ in (self.entry_nom, self.entry_prenom, self.entry_email):
            champ.delete(0, "end")
        if self.classes:
            self.combo_classe.set(self.classes[0].nom)

    def on_selection(self, _evenement=None):
        selection = self.tableau.selection()
        if not selection or not self.peut_modifier:
            return
        valeurs = [str(v) for v in self.tableau.item(selection[0], "values")]
        self.selection_id = int(valeurs[0])
        for champ, valeur in ((self.entry_nom, valeurs[1]), (self.entry_prenom, valeurs[2]),
                              (self.entry_email, valeurs[3])):
            champ.delete(0, "end")
            champ.insert(0, valeur)
        if valeurs[4] in self.ids_classes:
            self.combo_classe.set(valeurs[4])

    def _lire_formulaire(self):
        classe_id = self.ids_classes.get(self.combo_classe.get())
        if classe_id is None:
            raise ValidationError("Veuillez choisir une classe.")
        email = self.entry_email.get().strip() or None
        return Etudiant(self.entry_nom.get(), self.entry_prenom.get(),
                        classe_id, email, self.selection_id)

    # ---------- actions ----------
    def ajouter(self):
        try:
            etudiant = self._lire_formulaire()
            etudiant.id = None
            self.service.ajouter(etudiant)
        except ValidationError as erreur:
            messagebox.showwarning("Données invalides", str(erreur))
            return
        except sqlite3.IntegrityError:
            messagebox.showerror("Erreur", "Cette adresse e-mail est déjà utilisée.")
            return
        self.charger()

    def modifier(self):
        if self.selection_id is None:
            messagebox.showinfo("Modification", "Sélectionnez d'abord un étudiant dans le tableau.")
            return
        try:
            self.service.modifier(self._lire_formulaire())
        except ValidationError as erreur:
            messagebox.showwarning("Données invalides", str(erreur))
            return
        except sqlite3.IntegrityError:
            messagebox.showerror("Erreur", "Cette adresse e-mail est déjà utilisée.")
            return
        self.charger()

    def supprimer(self):
        if self.selection_id is None:
            messagebox.showinfo("Suppression", "Sélectionnez d'abord un étudiant dans le tableau.")
            return
        if messagebox.askyesno("Confirmation",
                               "Supprimer cet étudiant ? Toutes ses notes seront aussi supprimées."):
            self.service.supprimer(self.selection_id)
            self.charger()