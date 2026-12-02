PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS utilisateur (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    login TEXT NOT NULL UNIQUE,
    mot_de_passe_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('admin', 'enseignant', 'responsable'))
);

CREATE TABLE IF NOT EXISTS classe (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL UNIQUE,
    specialite TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS etudiant (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL,
    prenom TEXT NOT NULL,
    email TEXT UNIQUE,
    classe_id INTEGER NOT NULL,
    FOREIGN KEY (classe_id) REFERENCES classe(id)
);

CREATE TABLE IF NOT EXISTS matiere (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL UNIQUE,
    coefficient REAL NOT NULL CHECK (coefficient > 0)
);

CREATE TABLE IF NOT EXISTS classe_matiere (
    classe_id INTEGER NOT NULL,
    matiere_id INTEGER NOT NULL,
    semestre INTEGER NOT NULL CHECK (semestre IN (1, 2)),
    PRIMARY KEY (classe_id, matiere_id, semestre),
    FOREIGN KEY (classe_id) REFERENCES classe(id),
    FOREIGN KEY (matiere_id) REFERENCES matiere(id)
);

CREATE TABLE IF NOT EXISTS note (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    etudiant_id INTEGER NOT NULL,
    matiere_id INTEGER NOT NULL,
    type_evaluation TEXT NOT NULL CHECK (type_evaluation IN ('devoir', 'examen', 'tp')),
    valeur REAL NOT NULL CHECK (valeur >= 0 AND valeur <= 20),
    semestre INTEGER NOT NULL CHECK (semestre IN (1, 2)),
    date_eval TEXT NOT NULL,
    FOREIGN KEY (etudiant_id) REFERENCES etudiant(id) ON DELETE CASCADE,
    FOREIGN KEY (matiere_id) REFERENCES matiere(id)
);