import streamlit as st
from auth import register_user, authenticate_user
import time
from st_pages import hide_pages
import st_pages

st.set_page_config(page_title=None, page_icon=None, layout="centered", initial_sidebar_state="collapsed")


st.markdown("""
            <style>
            [data-testid="stSidebar"] {
                display: none
            }

            [data-testid="collapsedControl"] {
                display: none
            }
            </style>
            """, unsafe_allow_html=True)

if 'is_authenticated' not in st.session_state:
    st.session_state.is_authenticated = False

# ---------------------Partie Authentification -----------------------------
if not st.session_state.is_authenticated:
    st.title("Espace Authentification")

    choice = st.selectbox("Choisir une option", ["Connexion", "Inscription"])

    if choice == "Inscription":
        st.subheader("Créer un compte")
        nom = st.text_input("Nom")
        email = st.text_input("Email")
        password = st.text_input("Mot de passe", type="password")

        if st.button("S'inscrire"):
            if register_user(nom, email, password, "etudiant"):
                st.success(f"Compte {nom} créé avec succès !")
                time.sleep(2)  # Pause de 2 secondes pour lire le message
                st.rerun()
            else:
                st.error("Erreur : Email déjà utilisé.")

    elif choice == "Connexion":
        st.subheader("Se connecter")
        email = st.text_input("Email")
        password = st.text_input("Mot de passe", type="password")

        if st.button("Se connecter"):
            with st.spinner("Connecting..."):
                role = authenticate_user(email, password)
                if role:
                    st.session_state.email = email
                    st.session_state.role = role
                    st.session_state.is_authenticated = True
                    st.success(f"Bienvenue {email} ! Redirection vers l'espace {role}...")
                    time.sleep(2)  # Pause de 2 secondes pour lire le message

                    if role == "etudiant":
                        try:
                            st.switch_page("pages/etudiant.py")
                        except Exception as e:
                            st.error(f"Erreur de navigation : {e}")
                            st.write("Tentative de redirection vers pages/etudiant.py")
                else:
                    st.error("Email ou mot de passe incorrect.")

# Si déjà authentifié, rediriger directement
else:
    if st.session_state.role == "etudiant":
        try:
            st.switch_page("pages/etudiant.py")
        except Exception as e:
            st.error(f"Erreur de navigation : {e}")
            st.button("Se déconnecter", on_click=lambda: st.session_state.clear())


