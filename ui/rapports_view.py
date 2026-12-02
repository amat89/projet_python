
import customtkinter as ctk
from tkinter import filedialog, messagebox

from services.rapport_service import RapportService


class RapportsView(ctk.CTkFrame):

    def __init__(self, parent, app, utilisateur):
        super().__init__(parent, fg_color="transparent")

        self.service = RapportService(app.db)
        self.app = app

        ctk.CTkLabel(
            self,
            text="Génération des rapports",
            font=ctk.CTkFont(size=25, weight="bold")
        ).pack(anchor="w", pady=20)

        self.classe = ctk.CTkOptionMenu(
            self,
            values=["Toutes"] + [
                c.nom for c in app.classes.lister()
            ]
        )
        self.classe.pack(anchor="w", pady=10)

        self.semestre = ctk.CTkOptionMenu(
            self, values=["Tous", "1", "2"]
        )
        self.semestre.pack(anchor="w", pady=10)

        ctk.CTkButton(
            self,
            text="Exporter en CSV",
            command=lambda: self.exporter("csv")
        ).pack(fill="x", pady=7)

        ctk.CTkButton(
            self,
            text="Exporter en Excel",
            command=lambda: self.exporter("xlsx")
        ).pack(fill="x", pady=7)

        ctk.CTkButton(
            self,
            text="Exporter en PDF",
            command=lambda: self.exporter("pdf")
        ).pack(fill="x", pady=7)

    def exporter(self, format_fichier):
        extensions = {
            "csv": ".csv",
            "xlsx": ".xlsx",
            "pdf": ".pdf"
        }

        chemin = filedialog.asksaveasfilename(
            defaultextension=extensions[format_fichier],
            filetypes=[
                (format_fichier.upper(), "*" + extensions[format_fichier])
            ]
        )

        if not chemin:
            return

        classe = self.classe.get()
        classe = None if classe == "Toutes" else classe

        semestre = self.semestre.get()
        semestre = None if semestre == "Tous" else int(semestre)

        try:
            if format_fichier == "csv":
                self.service.exporter_csv(
                    chemin, classe, semestre
                )
            elif format_fichier == "xlsx":
                self.service.exporter_excel(
                    chemin, classe, semestre
                )
            else:
                self.service.exporter_pdf(
                    chemin, classe, semestre
                )

            messagebox.showinfo(
                "Succès",
                f"Rapport créé avec succès :\n{chemin}"
            )

        except Exception as e:
            messagebox.showerror("Erreur", str(e))
