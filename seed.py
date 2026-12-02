import random
from database.connection import Database

random.seed(42)

NOMS = ["Ben Ali", "Trabelsi", "Gharbi", "Jlassi", "Mansouri", "Hammami",
        "Saidi", "Khelifi", "Dridi", "Chaabane"]
PRENOMS = ["Sami", "Amine", "Yasmine", "Rim", "Mehdi", "Nour",
           "Khalil", "Ines", "Walid", "Sarra"]
MATIERES = [("Python", 3), ("Bases de données", 3), ("POO Java", 2.5),
            ("UML", 1.5), ("Développement web", 2), ("Anglais", 1)]
CLASSES = [("DSI2", "Développement"), ("DSI3", "Développement")]


def borner(x):
    return round(max(0, min(20, x)), 2)


def main():
    db = Database()
    db.initialiser()
    with db.get_connection() as conn:
        if conn.execute("SELECT COUNT(*) FROM etudiant").fetchone()[0] > 0:
            print("La base contient déjà des données. Supprime academique.db pour recommencer.")
            return

        for nom, spec in CLASSES:
            conn.execute("INSERT INTO classe (nom, specialite) VALUES (?, ?)", (nom, spec))
        for nom, coef in MATIERES:
            conn.execute("INSERT INTO matiere (nom, coefficient) VALUES (?, ?)", (nom, coef))
        for classe_id in (1, 2):
            for matiere_id in range(1, len(MATIERES) + 1):
                for sem in (1, 2):
                    conn.execute(
                        "INSERT INTO classe_matiere (classe_id, matiere_id, semestre) VALUES (?, ?, ?)",
                        (classe_id, matiere_id, sem),
                    )

        for i in range(30):
            nom, prenom = random.choice(NOMS), random.choice(PRENOMS)
            classe_id = 1 if i < 15 else 2
            cur = conn.execute(
                "INSERT INTO etudiant (nom, prenom, email, classe_id) VALUES (?, ?, ?, ?)",
                (nom, prenom, f"{prenom.lower()}.{nom.lower().replace(' ', '')}{i}@iset.tn", classe_id),
            )
            etudiant_id = cur.lastrowid
            niveau = random.gauss(12, 3)  # niveau de base de l'étudiant
            for matiere_id in range(1, len(MATIERES) + 1):
                for sem in (1, 2):
                    for type_eval in ("devoir", "tp", "examen"):
                        valeur = borner(random.gauss(niveau, 2.5))
                        date_eval = f"2025-{(1 if sem == 1 else 4) + ('devoir', 'tp', 'examen').index(type_eval):02d}-15"
                        conn.execute(
                            """INSERT INTO note (etudiant_id, matiere_id, type_evaluation, valeur, semestre, date_eval)
                               VALUES (?, ?, ?, ?, ?, ?)""",
                            (etudiant_id, matiere_id, type_eval, valeur, sem, date_eval),
                        )
    print("Données de test créées : 2 classes, 6 matières, 30 étudiants.")


if __name__ == "__main__":
    main()