
from pathlib import Path
import pandas as pd

from services.analyse_service import AnalyseService


class RapportService:

    def __init__(self, database):
        self.db = database
        self.analyse = AnalyseService(database)

    def exporter_csv(self, chemin, classe=None, semestre=None):
        df = self.analyse.classement(classe, semestre)
        df.to_csv(chemin, index=False, encoding="utf-8-sig")
        return chemin

    def exporter_excel(self, chemin, classe=None, semestre=None):
        df = self.analyse.classement(classe, semestre)

        with pd.ExcelWriter(chemin, engine="openpyxl") as writer:
            df.to_excel(
                writer,
                sheet_name="Classement",
                index=False
            )

            statistiques = self.analyse.statistiques_generales(semestre)
            pd.DataFrame([statistiques]).to_excel(
                writer,
                sheet_name="Statistiques",
                index=False
            )

        return chemin

    def exporter_pdf(self, chemin, classe=None, semestre=None):
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.platypus import (
            SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        )

        df = self.analyse.classement(classe, semestre)

        document = SimpleDocTemplate(
            str(chemin),
            pagesize=landscape(A4)
        )

        styles = getSampleStyleSheet()
        elements = []

        titre = "Rapport de classement des étudiants"
        elements.append(Paragraph(titre, styles["Title"]))
        elements.append(Spacer(1, 20))

        if classe:
            elements.append(
                Paragraph(f"Classe : {classe}", styles["Normal"])
            )

        if semestre:
            elements.append(
                Paragraph(f"Semestre : {semestre}", styles["Normal"])
            )

        elements.append(Spacer(1, 15))

        donnees = [[
            "Rang", "ID", "Nom", "Prénom", "Classe", "Moyenne"
        ]]

        for _, ligne in df.iterrows():
            donnees.append([
                str(ligne["rang"]),
                str(ligne["etudiant_id"]),
                str(ligne["nom"]),
                str(ligne["prenom"]),
                str(ligne["classe"]),
                str(ligne["moyenne"])
            ])

        tableau = Table(donnees, repeatRows=1)

        tableau.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2563EB")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("PADDING", (0, 0), (-1, -1), 8),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.lightgrey])
        ]))

        elements.append(table)
        document.build(elements)

        return chemin
