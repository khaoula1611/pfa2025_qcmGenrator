import logging
import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime



# Style CSS minimal pour la table
st.markdown("""
    <style>
    .stDataFrame {
        width: 100%;
    }
    .stDataFrame td, .stDataFrame th {
        text-align: center !important;
    }
    </style>
""", unsafe_allow_html=True)

if 'is_authenticated' not in st.session_state or not st.session_state.is_authenticated:
    st.switch_page("app.py")

if 'email' not in st.session_state:
    st.warning("Vous devez être connecté pour accéder à cette page.")
    st.switch_page("../app.py")


def get_db_connection():
    conn = sqlite3.connect('quiz.db')
    conn.row_factory = sqlite3.Row
    return conn


def get_student_id(email):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT id FROM utilisateur WHERE email = ?', (email,))
    result = cursor.fetchone()
    conn.close()
    return result['id'] if result else None


def get_user_history(student_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            SELECT module as module_name, 
                   hs.score_total as score_total, 
                   hs.date_session as date_session,
                   MAX(hs.score_total) OVER (PARTITION BY module) as best_score
            FROM historique_scores hs
            WHERE hs.etudiant_id = ?
            ORDER BY hs.date_session DESC
        ''', (student_id,))
    except Exception as e:
        logging.error(f"Error executing query: {e}")
        raise
    history = cursor.fetchall()
    conn.close()
    return history

# Page principale
st.title("📊 Historique des Quiz")

student_id = get_student_id(st.session_state.email)
if student_id:
    # Récupérer l'historique
    history = get_user_history(student_id)

    if history:
        # Créer une section pour afficher le meilleur score
        best_scores = {}
        for record in history:
            module_name = record['module_name']
            best_score = record['best_score']
            best_scores[module_name] = best_score

        # Afficher les meilleurs scores de chaque module
        st.subheader("🎯 Meilleurs Scores")
        for module, score in best_scores.items():
            st.write(f"**{module}**: {score}/10")

        # Créer un DataFrame pour l'affichage
        data = []
        for record in history:
            date_str = record['date_session'].strip()
            print(f"Debug: Date trouvée -> '{date_str}'")  # 🔍 Debugging
            date = datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')
            data.append({
                'Module': record['module_name'],
                'Score': f"{record['score_total']}/10",
                'Date': date.strftime('%d/%m/%Y %H:%M')
            })

        df = pd.DataFrame(data)

        # Afficher la table
        st.dataframe(
            df,
            hide_index=True,
            column_config={
                "Module": st.column_config.TextColumn("Module"),
                "Score": st.column_config.TextColumn("Score"),
                "Date": st.column_config.TextColumn("Date")
            },
            use_container_width=True
        )
    else:
        st.info("Vous n'avez pas encore passé de quiz. Commencez maintenant pour voir votre progression !")

# Bouton pour retourner à la page du quiz
if st.button("🎯 Retourner au Quiz"):
    st.switch_page("pages/etudiant.py")
