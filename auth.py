import sqlite3
import bcrypt

def register_user(nom, email, password, role):
    conn = sqlite3.connect("quiz.db")
    cursor = conn.cursor()

    # Vérifier si l'email existe déjà
    cursor.execute("SELECT email FROM utilisateur WHERE email = ?", (email,))
    existing_email = cursor.fetchone()

    if existing_email:
        return False  # L'email existe déjà

    hashed_password = bcrypt.hashpw(password.encode(), bcrypt.gensalt())

    try:
        cursor.execute("INSERT INTO utilisateur (nom, email, password, role) VALUES (?, ?, ?, ?)",
                       (nom, email, hashed_password, role))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def authenticate_user(email, password):
    conn = sqlite3.connect("quiz.db")
    cursor = conn.cursor()
    cursor.execute("SELECT password, role FROM utilisateur WHERE email = ?", (email,))
    result = cursor.fetchone()

    if result and bcrypt.checkpw(password.encode(), result[0]):
        return result[1]  # Retourne le rôle ('professeur' ou 'etudiant')
    return None

