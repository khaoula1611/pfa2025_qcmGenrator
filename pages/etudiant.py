import logging

import streamlit as st
import sqlite3
import openai
from datetime import datetime
from openai import OpenAI


# Configuration de la page
st.set_page_config(
    page_title="Quiz App",
    page_icon="📚",
    layout="wide"

)
client = OpenAI(
    api_key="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"
)
# Style CSS
st.markdown("""
    <style>
    .main > div {
        padding: 2rem;
    }
    .stButton button {
        width: 100%;
        background-color: #4CAF50;
        color: white;
        padding: 0.8rem;
        border-radius: 5px;
        font-size: 1.1rem;
    }
    .quiz-question {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1.5rem 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .quiz-options {
        margin-top: 1rem;
        padding: 1rem;
    }
    .quiz-option {
        padding: 0.8rem;
        margin: 0.5rem 0;
        border: 1px solid #dee2e6;
        border-radius: 5px;
        cursor: pointer;
    }
    .quiz-option:hover {
        background-color: #f8f9fa;
    }
    .score-display {
        font-size: 1.5rem;
        font-weight: bold;
        color: #4CAF50;
        text-align: center;
        padding: 1.5rem;
        background-color: #f1f8e9;
        border-radius: 10px;
        margin: 1.5rem 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
     .sidebar-history {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 5px;
        margin-bottom: 1rem;
    }
    .history-item {
        padding: 0.5rem;
        border-bottom: 1px solid #eee;
    }
    .score-badge {
        background-color: #4CAF50;
        color: white;
        padding: 0.2rem 0.5rem;
        border-radius: 3px;
        font-size: 0.9em;
    }
    </style>
    """, unsafe_allow_html=True)

if 'is_authenticated' not in st.session_state or not st.session_state.is_authenticated:
    st.switch_page("app.py")

if 'email' not in st.session_state:
    st.warning("Vous devez être connecté pour accéder à cette page.")
    st.switch_page("app.py")


# Fonctions de base de données (inchangées)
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


# Fonction modifiée pour la génération des questions
def generate_questions(module_name):
    prompt = f"""Générez un QCM de 10 questions sur {module_name}. 
    Pour chaque question, suivez strictement ce format :
    Q1. [La question]
    A) [Option A]
    B) [Option B]
    C) [Option C]
    D) [Option D]
    CORRECT: [La lettre correcte]

    Les questions doivent être pertinentes pour {module_name}."""

    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "Vous êtes un expert en création de QCM techniques."},
            {"role": "user", "content": prompt}
        ],
        max_tokens=1500,
        temperature=0.7
    )

    # Traitement amélioré du texte de réponse
    raw_questions = response.choices[0].message.content.strip().split('\n\n')
    processed_questions = []

    for raw_question in raw_questions:
        lines = raw_question.strip().split('\n')
        if len(lines) >= 6:  # Question + 4 options + correct answer
            question_dict = {
                'question': lines[0].replace('Q1.', '').strip(),
                'options': [
                    lines[1].replace('A)', '').strip(),
                    lines[2].replace('B)', '').strip(),
                    lines[3].replace('C)', '').strip(),
                    lines[4].replace('D)', '').strip()
                ],
                'correct': lines[5].replace('CORRECT:', '').strip().upper()
            }
            processed_questions.append(question_dict)

    return processed_questions

def get_user_history(student_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            SELECT module as module_name, 
                   hs.score_total,
                   hs.date_session,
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

# Interface principale
st.title("🎓 Quiz d'Apprentissage")

# Sélection du module
modules = ["Python", "Java", "C++", "POO"]
selected_module = st.selectbox("📚 Choisissez votre module", modules)

if st.button("🚀 Commencer le Quiz"):
    with st.spinner("Génération des questions en cours..."):
        questions = generate_questions(selected_module)
        st.session_state.questions = questions
        st.session_state.current_score = 0
        st.session_state.answers = {}
        st.session_state.quiz_started = True

if 'quiz_started' in st.session_state and st.session_state.quiz_started:
    for i, q in enumerate(st.session_state.questions):
        with st.container():
            st.markdown(f"""
            <div class="quiz-question">
                <h3>Question {i + 1}</h3>
                <p>{q['question']}</p>
            </div>
            """, unsafe_allow_html=True)

            # Options de réponse avec radio buttons
            answer = st.radio(
                "Choisissez votre réponse:",
                options=q['options'],
                key=f"q_{i}",
                index=None
            )

            if answer:
                answer_index = q['options'].index(answer)
                st.session_state.answers[i] = chr(65 + answer_index)  # Convertit l'index en lettre (A, B, C, D)

    if st.button("📝 Soumettre le Quiz"):
        score = 0
        feedback = []

        for i, q in enumerate(st.session_state.questions):
            if i in st.session_state.answers:
                user_answer = st.session_state.answers[i]
                correct = q['correct']
                is_correct = user_answer == correct
                score += 1 if is_correct else 0

                feedback.append({
                    'question': q['question'],
                    'user_answer': user_answer,
                    'correct_answer': correct,
                    'is_correct': is_correct
                })

        # Affichage du score
        st.markdown(f"""
        <div class="score-display">
            Votre score: {score}/{len(st.session_state.questions)}
        </div>
        """, unsafe_allow_html=True)
        # Sauvegarder le score dans la base de données
        student_id = get_student_id(st.session_state.email)
        if student_id:
            conn = get_db_connection()
            cursor = conn.cursor()
            try:
                # Open a connection to the database
                conn = get_db_connection()
                cursor = conn.cursor()

                # Execute the INSERT statement
                cursor.execute('''
                    INSERT INTO historique_scores (etudiant_id, score_total, module)
                    VALUES (?, ?, ?)
                ''', (student_id, score, selected_module))

                # Commit the transaction
                conn.commit()

            except sqlite3.Error as e:
                # Handle any database errors
                print(f"Database error: {e}")

            finally:
                # Ensure the connection is closed properly
                if conn:
                    conn.close()
        # Affichage du feedback détaillé
        st.subheader("📋 Récapitulatif")
        for f in feedback:
            status = "✅" if f['is_correct'] else "❌"
            st.markdown(f"""
            <div class="quiz-question">
                <p>{status} {f['question']}</p>
                <p>Votre réponse: {f['user_answer']}</p>
                <p>Réponse correcte: {f['correct_answer']}</p>
            </div>
            """, unsafe_allow_html=True)



# [Reste du code pour la génération de questions et le quiz reste inchangé]
