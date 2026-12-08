import streamlit as st
import json
import os
from datetime import date

DATA_FILE = "operations.json"

def load_operations():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return []
    return []

def save_operations(items):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=4)

st.set_page_config(page_title="Gestion de maintenance", page_icon="🛠️", layout="centered")
st.title("🛠️ GESTION DES OPERATIONS DE MAINTENANCE")
st.caption("Application de suivi des opérations de maintenance")

operations = load_operations()
menu = st.sidebar.radio(
    "Menu",
    ["Ajouter une opération", "Afficher toutes les opérations",
     "Rechercher par identifiant", "Modifier une opération",
     "Supprimer une opération", "Statistiques"]
)

def display_table(items):
    if items:
        st.dataframe(items, use_container_width=True, hide_index=True)
    else:
        st.info("Aucune opération enregistrée.")

if menu == "Ajouter une opération":
    st.subheader("Ajouter une opération")
    with st.form("add_form"):
        ident = st.text_input("Identifiant")
        machine = st.text_input("Nom de la machine")
        description = st.text_area("Description de l'opération")
        op_date = st.date_input("Date", value=date.today())
        technician = st.text_input("Technicien")
        status = st.selectbox("État", ["En attente", "En cours", "Terminée"])
        submitted = st.form_submit_button("Ajouter")
    if submitted:
        if not ident.strip():
            st.error("L'identifiant est obligatoire.")
        elif any(str(x.get("identifiant", "")) == ident.strip() for x in operations):
            st.error("Cet identifiant existe déjà.")
        else:
            operations.append({
                "identifiant": ident.strip(),
                "machine": machine.strip(),
                "description": description.strip(),
                "date": str(op_date),
                "technicien": technician.strip(),
                "etat": status
            })
            save_operations(operations)
            st.success("Opération ajoutée avec succès.")

elif menu == "Afficher toutes les opérations":
    st.subheader("Toutes les opérations")
    display_table(operations)

elif menu == "Rechercher par identifiant":
    st.subheader("Rechercher une opération")
    ident = st.text_input("Identifiant à rechercher")
    if st.button("Rechercher"):
        found = [x for x in operations if str(x.get("identifiant", "")) == ident.strip()]
        display_table(found)

elif menu == "Modifier une opération":
    st.subheader("Modifier une opération")
    ids = [str(x.get("identifiant", "")) for x in operations]
    if not ids:
        st.info("Aucune opération à modifier.")
    else:
        selected = st.selectbox("Choisir l'identifiant", ids)
        item = next(x for x in operations if str(x.get("identifiant", "")) == selected)
        with st.form("edit_form"):
            machine = st.text_input("Nom de la machine", item.get("machine", ""))
            description = st.text_area("Description", item.get("description", ""))
            technician = st.text_input("Technicien", item.get("technicien", ""))
            status = st.selectbox("État", ["En attente", "En cours", "Terminée"],
                                  index=["En attente", "En cours", "Terminée"].index(item.get("etat", "En attente"))
                                  if item.get("etat", "En attente") in ["En attente", "En cours", "Terminée"] else 0)
            submitted = st.form_submit_button("Enregistrer les modifications")
        if submitted:
            item.update({"machine": machine.strip(), "description": description.strip(),
                         "technicien": technician.strip(), "etat": status})
            save_operations(operations)
            st.success("Opération modifiée.")

elif menu == "Supprimer une opération":
    st.subheader("Supprimer une opération")
    ids = [str(x.get("identifiant", "")) for x in operations]
    if not ids:
        st.info("Aucune opération à supprimer.")
    else:
        selected = st.selectbox("Choisir l'identifiant à supprimer", ids)
        if st.button("Supprimer", type="primary"):
            operations = [x for x in operations if str(x.get("identifiant", "")) != selected]
            save_operations(operations)
            st.success("Opération supprimée.")

elif menu == "Statistiques":
    st.subheader("Statistiques")
    total = len(operations)
    done = sum(1 for x in operations if x.get("etat") == "Terminée")
    ongoing = sum(1 for x in operations if x.get("etat") == "En cours")
    pending = sum(1 for x in operations if x.get("etat") == "En attente")
    c1, c2 = st.columns(2)
    c1.metric("Total", total)
    c2.metric("Terminées", done)
    c1.metric("En cours", ongoing)
    c2.metric("En attente", pending)
