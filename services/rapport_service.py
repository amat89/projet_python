from datetime import date
from io import BytesIO
from pathlib import Path

import pandas as pd
from matplotlib.figure import Figure
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from services.analyse_service import AnalyseService
from services.avance_service import AvanceService, ORDRE_CATEGORIES
from services.difficulte_service import DifficulteService

DOSSIER_RAPPORTS = Path(__file__).resolve().parent.parent / "rapports"


class RapportService:
    """Génération des exports (CSV, Excel) et des rapports PDF."""

    def __init__(self, database, dossier=DOSSIER_RAPPORTS):
        self.db = database
        self.analyse = AnalyseService(database)
        self.avance = AvanceService(database)
        self.difficulte = DifficulteService(database)
        self.dossier = Path(dossier)
        self.dossier.mkdir(parents=True, exist_ok=True)
        self.styles = getSampleStyleSheet()

    # ================= Outils internes =================
    def _chemin(self, nom, extension):
        nom = nom.replace(" ", "_")
        return self.dossier / f"{nom}_{date.today().isoformat()}.{extension}"

    def _infos_etudiant(self, etudiant_id):
        df = self.avance.classification()
        ligne = df[df["etudiant_id"] == etudiant_id]
        if ligne.empty:
            raise ValueError("Aucune note enregistrée pour cet étudiant.")
        return ligne.iloc[0], len(df)

    def _moyenne_semestre(self, etudiant_id, semestre):
        df = self.analyse.moyennes_etudiants(semestre)
        ligne = df[df["etudiant_id"] == etudiant_id]
        return float(ligne["moyenne"].iloc[0]) if not ligne.empty else None

    @staticmethod
    def _tableau(df):
        donnees = [list(df.columns)] + df.astype(str).values.tolist()
        t = Table(donnees, repeatRows=1)
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2c3e50")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f4f6")]),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))
        return t

    @staticmethod
    def _image(fig, largeur_cm=16):
        """Convertit une figure Matplotlib en image pour ReportLab."""
        buf = BytesIO()
        fig.savefig(buf, format="png")
        buf.seek(0)
        w, h = fig.get_size_inches()
        return Image(buf, width=largeur_cm * cm, height=largeur_cm * cm * h / w)

    def _titre(self, texte):
        return Paragraph(texte, self.styles["Title"])

    def _sous_titre(self, texte):
        return Paragraph(texte, self.styles["Heading2"])

    def _texte(self, texte):
        return Paragraph(texte, self.styles["Normal"])

    @staticmethod
    def _construire_pdf(chemin, titre, elements):
        doc = SimpleDocTemplate(
            str(chemin), pagesize=A4, title=titre,
            leftMargin=2 * cm, rightMargin=2 * cm, topMargin=2 * cm, bottomMargin=2 * cm,
        )
        doc.build(elements)
        return chemin

    # ================= Exports CSV / Excel =================
    def exporter_csv(self, df, nom):
        chemin = self._chemin(nom, "csv")
        # séparateur ";" et UTF-8 avec BOM : s'ouvre correctement dans Excel
        df.to_csv(chemin, index=False, sep=";", encoding="utf-8-sig")
        return chemin

    def exporter_excel(self, feuilles, nom):
        """feuilles : dictionnaire {nom_de_feuille: DataFrame}."""
        chemin = self._chemin(nom, "xlsx")
        with pd.ExcelWriter(chemin, engine="openpyxl") as writer:
            for nom_feuille, df in feuilles.items():
                nom_feuille = nom_feuille[:31]
                df.to_excel(writer, sheet_name=nom_feuille, index=False)
                ws = writer.sheets[nom_feuille]
                for colonne in ws.columns:  # ajuste la largeur des colonnes
                    largeur = max(len(str(c.value)) if c.value is not None else 0 for c in colonne)
                    ws.column_dimensions[colonne[0].column_letter].width = min(largeur + 2, 60)
        return chemin

    def exporter_resultats(self):
        """Exporte les résultats globaux : un fichier Excel (plusieurs feuilles) et un CSV."""
        classement = self.analyse.classement()
        feuilles = {
            "Classement": classement,
            "Stats par matière": self.analyse.stats_par_matiere(),
            "Classes": self.analyse.comparer_classes(),
            "A accompagner": self.difficulte.liste_accompagnement(),
            "Anomalies": self.avance.detecter_anomalies(),
        }
        return [
            self.exporter_excel(feuilles, "resultats"),
            self.exporter_csv(classement, "classement"),
        ]

    # ================= Relevé de notes =================
    def releve_notes(self, etudiant_id, semestre):
        """DataFrame : une ligne par matière avec devoir, examen, TP et moyenne."""
        notes = self.analyse.charger_notes(semestre)
        df = notes[notes["etudiant_id"] == etudiant_id]
        if df.empty:
            return pd.DataFrame()
        pivot = df.pivot_table(index=["matiere", "coefficient"], columns="type_evaluation",
                               values="valeur", aggfunc="mean")
        pivot["moyenne"] = df.groupby(["matiere", "coefficient"])["valeur"].mean()
        pivot = pivot.round(2).reset_index()
        pivot.columns.name = None
        return pivot

    def releve_semestre_pdf(self, etudiant_id, semestre):
        info, _ = self._infos_etudiant(etudiant_id)
        releve = self.releve_notes(etudiant_id, semestre)
        if releve.empty:
            raise ValueError(f"Aucune note pour le semestre {semestre}.")

        moyenne_sem = round((releve["moyenne"] * releve["coefficient"]).sum()
                            / releve["coefficient"].sum(), 2)
        affichage = releve.rename(columns={
            "matiere": "Matière", "coefficient": "Coef.", "devoir": "Devoir",
            "examen": "Examen", "tp": "TP", "moyenne": "Moyenne",
        }).astype(object).fillna("-")

        nom_complet = f"{info['prenom']} {info['nom']}"
        elements = [
            self._titre(f"Relevé de notes - Semestre {semestre}"),
            self._texte(f"<b>Étudiant :</b> {nom_complet}"),
            self._texte(f"<b>Classe :</b> {info['classe']}"),
            Spacer(1, 0.6 * cm),
            self._tableau(affichage),
            Spacer(1, 0.6 * cm),
            self._texte(f"<b>Moyenne générale du semestre :</b> {moyenne_sem} / 20"),
        ]
        chemin = self._chemin(f"releve_S{semestre}_{info['prenom']}_{info['nom']}", "pdf")
        return self._construire_pdf(chemin, "Relevé de notes", elements)

    # ================= Fiche individuelle =================
    def fiche_individuelle_pdf(self, etudiant_id):
        info, total = self._infos_etudiant(etudiant_id)
        comp = self.avance.comparaison_intelligente(etudiant_id)
        s1 = self._moyenne_semestre(etudiant_id, 1)
        s2 = self._moyenne_semestre(etudiant_id, 2)

        resume = pd.DataFrame([{
            "Moyenne générale": info["moyenne"],
            "Rang général": f"{info['rang']}/{total}",
            "Rang classe": f"{comp['rang_classe']}/{comp['effectif']}",
            "Catégorie": info["categorie"],
            "Moyenne S1": s1 if s1 is not None else "-",
            "Moyenne S2": s2 if s2 is not None else "-",
        }])
        details = comp["details"].rename(columns={
            "matiere": "Matière", "moyenne_etudiant": "Moyenne étudiant",
            "moyenne_classe": "Moyenne classe", "ecart": "Écart", "position": "Position",
        })
        historique = self.analyse.evolution_etudiant(etudiant_id).rename(columns={
            "date_eval": "Date", "matiere": "Matière", "type_evaluation": "Type", "valeur": "Note",
        })

        # graphique : étudiant vs moyenne de la classe
        fig = Figure(figsize=(7, 3.4), dpi=130)
        ax = fig.add_subplot(111)
        x = list(range(len(comp["details"])))
        largeur = 0.38
        ax.bar([i - largeur / 2 for i in x], comp["details"]["moyenne_etudiant"], largeur, label="Étudiant")
        ax.bar([i + largeur / 2 for i in x], comp["details"]["moyenne_classe"], largeur, label="Moyenne de la classe")
        ax.axhline(10, color="red", linestyle="--", linewidth=0.8)
        ax.set_xticks(x)
        ax.set_xticklabels(comp["details"]["matiere"], rotation=20, ha="right", fontsize=8)
        ax.set_ylim(0, 20)
        ax.set_ylabel("Moyenne / 20")
        ax.set_title("Comparaison avec la classe")
        ax.legend(fontsize=8)
        fig.tight_layout()

        nom_complet = f"{info['prenom']} {info['nom']}"
        elements = [
            self._titre("Fiche individuelle des résultats"),
            self._texte(f"<b>Étudiant :</b> {nom_complet}"),
            self._texte(f"<b>Classe :</b> {info['classe']}"),
            Spacer(1, 0.5 * cm),
            self._tableau(resume),
            Spacer(1, 0.5 * cm),
            self._sous_titre("Résultats par matière"),
            self._tableau(details),
            Spacer(1, 0.4 * cm),
            self._image(fig),
            Spacer(1, 0.4 * cm),
            self._sous_titre("Historique des évaluations"),
            self._tableau(historique),
        ]
        chemin = self._chemin(f"fiche_{info['prenom']}_{info['nom']}", "pdf")
        return self._construire_pdf(chemin, "Fiche individuelle", elements)

    # ================= Rapport statistique d'une classe =================
    def rapport_classe_pdf(self, classe_nom):
        moy = self.avance.classification()
        c = moy[moy["classe"] == classe_nom].reset_index(drop=True)
        if c.empty:
            raise ValueError(f"Classe introuvable ou sans notes : {classe_nom}")
        c["rang"] = c.index + 1

        taux = round((c["moyenne"] >= self.difficulte.seuil).mean() * 100, 1)
        resume = pd.DataFrame([{
            "Effectif": len(c),
            "Moyenne": round(c["moyenne"].mean(), 2),
            "Médiane": round(c["moyenne"].median(), 2),
            "Minimum": c["moyenne"].min(),
            "Maximum": c["moyenne"].max(),
            "Réussite": f"{taux} %",
            "Échec": f"{round(100 - taux, 1)} %",
        }])

        repartition = c["categorie"].value_counts().reindex(ORDRE_CATEGORIES, fill_value=0)
        tableau_cat = pd.DataFrame([{k.capitalize(): v for k, v in repartition.items()}])

        # statistiques par matière pour cette classe
        notes = self.analyse.charger_notes()
        nc = notes[notes["classe"] == classe_nom]
        par_etu = nc.groupby(["matiere", "etudiant_id"], as_index=False)["valeur"].mean()
        mat = par_etu.groupby("matiere")["valeur"].agg(moyenne="mean", mediane="median").round(2)
        mat["echec"] = par_etu.groupby("matiere")["valeur"].apply(
            lambda s: round((s < self.difficulte.seuil).mean() * 100, 1))
        mat = mat.reset_index().rename(columns={
            "matiere": "Matière", "moyenne": "Moyenne", "mediane": "Médiane", "echec": "Taux d'échec (%)"})

        classement = c[["rang", "nom", "prenom", "moyenne", "categorie"]].rename(columns={
            "rang": "Rang", "nom": "Nom", "prenom": "Prénom", "moyenne": "Moyenne", "categorie": "Catégorie"})

        # histogramme des moyennes
        fig = Figure(figsize=(7, 3), dpi=130)
        ax = fig.add_subplot(111)
        ax.hist(c["moyenne"], bins=range(0, 22, 2), edgecolor="white")
        ax.axvline(10, color="red", linestyle="--", linewidth=0.8)
        ax.set_xlabel("Moyenne générale")
        ax.set_ylabel("Nombre d'étudiants")
        ax.set_title(f"Distribution des moyennes - {classe_nom}")
        fig.tight_layout()

        elements = [
            self._titre(f"Rapport statistique - Classe {classe_nom}"),
            self._texte(f"<b>Spécialité :</b> {nota_specialite(nc)}"),
            Spacer(1, 0.5 * cm),
            self._sous_titre("Statistiques générales"),
            self._tableau(resume),
            Spacer(1, 0.4 * cm),
            self._sous_titre("Répartition par catégorie"),
            self._tableau(tableau_cat),
            Spacer(1, 0.4 * cm),
            self._image(fig),
            self._sous_titre("Résultats par matière"),
            self._tableau(mat),
            Spacer(1, 0.4 * cm),
            self._sous_titre("Classement des étudiants"),
            self._tableau(classement),
        ]
        chemin = self._chemin(f"rapport_classe_{classe_nom}", "pdf")
        return self._construire_pdf(chemin, "Rapport de classe", elements)


def nota_specialite(df_notes):
    """Spécialité de la classe (lue dans les notes chargées)."""
    return df_notes["specialite"].iloc[0] if not df_notes.empty else "-"