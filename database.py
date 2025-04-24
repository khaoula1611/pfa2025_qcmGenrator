import sqlite3

# Connexion à la base de données
conn = sqlite3.connect("quiz.db")
cursor = conn.cursor()

# Création des tables
cursor.execute('''
    CREATE TABLE IF NOT EXISTS utilisateur (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nom TEXT,
        email TEXT UNIQUE,
        password TEXT,
        role TEXT CHECK(role IN ('professeur', 'etudiant'))
    )
''')

# cursor.execute('''
#     CREATE TABLE IF NOT EXISTS module (
#         id INTEGER PRIMARY KEY AUTOINCREMENT,
#         nom TEXT,
#         status Text,
#         user_id INTEGER,
#         FOREIGN KEY(user_id) REFERENCES utilisateur(id)
#     )
# ''')

# cursor.execute('''
#     CREATE TABLE IF NOT EXISTS question (
#         id INTEGER PRIMARY KEY AUTOINCREMENT,
#         module_id INTEGER,
#         question TEXT NOT NULL,
#         FOREIGN KEY(module_id) REFERENCES module(id)
#     )
# ''')



# cursor.execute('''
#     CREATE TABLE IF NOT EXISTS reponse (
#         id INTEGER PRIMARY KEY AUTOINCREMENT,
#         etudiant_id INTEGER,
#         question_id INTEGER,
#         reponse TEXT,
#         score INTEGER DEFAULT 0,
#         date_reponse DATETIME DEFAULT CURRENT_TIMESTAMP,
#         FOREIGN KEY(etudiant_id) REFERENCES utilisateur(id),
#         FOREIGN KEY(question_id) REFERENCES question(id)
#     )
# ''')

cursor.execute('''
    CREATE TABLE historique_scores (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        etudiant_id INTEGER NOT NULL,
        score_total INTEGER NOT NULL,
        module TEXT NOT NULL,
        date_session DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(etudiant_id) REFERENCES utilisateur(id)
    )
''')

cursor.execute('''
    CREATE TABLE questions_repondus (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        etudiant_id INTEGER NOT NULL,
        question_id INTEGER NOT NULL,
        reponse TEXT NOT NULL,
        score INTEGER,
        FOREIGN KEY(etudiant_id) REFERENCES utilisateur(id),
        FOREIGN KEY(question_id) REFERENCES questions(id)
    )
''')


conn.commit()
conn.close()
