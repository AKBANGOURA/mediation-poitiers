import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
import plotly.express as px
import datetime

# --- CONFIGURATION DE LA PAGE ---
st.set_page_config(page_title="GIP Collectif Médiation - Pilotage", layout="wide")

st.title("🛡️ Système de Veille et Médiation - Grand Poitiers")
st.markdown("_Outil d'aide à la décision pour le GIP Collectif Médiation_")

# --- 1. BASE DE DONNÉES ET GÉNÉRATION DE DONNÉES (FICTIVES) ---
# Coordonnées des quartiers de Poitiers pour la carte
zones_data = {
    "Quartier": ["Couronneries", "Trois-Cités", "Bel-Air", "St-Éloi", "Centre-Ville", "Bus Vitalis"],
    "Lat": [46.595, 46.565, 46.578, 46.600, 46.582, 46.580],
    "Lon": [0.355, 0.350, 0.320, 0.365, 0.340, 0.340],
}
df_coords = pd.DataFrame(zones_data)

# Historique fictif pour l'analyse (Été vs Hiver)
historique = {
    "Date": pd.to_datetime(["2025-07-10", "2025-07-22", "2025-08-05", "2025-12-15", "2025-12-20", "2026-01-05", "2025-07-15"]),
    "Quartier": ["Couronneries", "Bus Vitalis", "Bus Vitalis", "Bel-Air", "Couronneries", "St-Éloi", "Trois-Cités"],
    "Type": ["Conflit d'usage", "Médiation Bus", "Médiation Bus", "Rupture de lien", "Veille technique", "Conflit d'usage", "Rupture de lien"],
    "Gravité": [3, 4, 2, 1, 2, 3, 2]
}
df_hist = pd.DataFrame(historique)
df_hist['Mois'] = df_hist['Date'].dt.strftime('%B')

# --- 2. BARRE LATÉRALE (SAISIE ET FILTRES) ---
st.sidebar.header("📝 Saisie de Rapport")
with st.sidebar.form("form_rapport"):
    secteur = st.selectbox("Secteur d'intervention", df_coords["Quartier"])
    mission = st.selectbox("Type de mission", ["Conflit d'usage", "Veille technique", "Médiation Bus", "Rupture de lien"])
    obs = st.text_area("Observations terrain")
    submit = st.form_submit_button("Enregistrer le rapport")

if submit:
    st.sidebar.success(f"Rapport enregistré pour le secteur {secteur}")

st.sidebar.markdown("---")
st.sidebar.header("🔍 Analyse et Filtres")

# Filtre par Quartier
quartiers_selectionnes = st.sidebar.multiselect(
    "Choisir les quartiers :", 
    options=df_hist["Quartier"].unique(),
    default=df_hist["Quartier"].unique()
)

# Filtre par Saison
saison = st.sidebar.radio("Période d'analyse :", ["Année complète", "Saison Été (Juillet/Août)", "Saison Hiver (Déc/Janv)"])

# Application des filtres
df_filtre = df_hist[df_hist["Quartier"].isin(quartiers_selectionnes)]
if saison == "Saison Été (Juillet/Août)":
    df_filtre = df_filtre[df_filtre['Date'].dt.month.isin([7, 8])]
elif saison == "Saison Hiver (Déc/Janv)":
    df_filtre = df_filtre[df_filtre['Date'].dt.month.isin([12, 1])]

# --- 3. AFFICHAGE DE LA CARTE ---
st.subheader("📍 Cartographie de la veille territoriale")
m = folium.Map(location=[46.5802, 0.3404], zoom_start=13)

for i, row in df_coords.iterrows():
    # On affiche les quartiers sélectionnés dans le filtre
    if row['Quartier'] in quartiers_selectionnes:
        folium.Marker(
            [row['Lat'], row['Lon']], 
            popup=f"Secteur : {row['Quartier']}",
            tooltip=row['Quartier'],
            icon=folium.Icon(color="blue", icon="info-sign")
        ).add_to(m)

st_folium(m, width="100%", height=400)

# --- 4. ANALYSE DYNAMIQUE ---
st.markdown("---")
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader(f"📊 Analyse des tendances : {saison}")
    if not df_filtre.empty:
        fig = px.bar(df_filtre, x="Mois", y="Gravité", color="Type", 
                     title="Intensité des missions par période",
                     barmode="group", color_discrete_sequence=px.colors.qualitative.Pastel)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Sélectionnez au moins un quartier pour voir les statistiques.")

with col2:
    st.subheader("📋 Indicateurs Clés")
    st.metric("Nombre d'interventions", len(df_filtre))
    if not df_filtre.empty:
        top_mission = df_filtre["Type"].mode()[0]
        st.write(f"**Mission prioritaire :** {top_mission}")
    
    st.info("""
    **Analyse de médiateur :**
    Cet outil permet de repérer que les interventions en 'Médiation Bus' sont plus intenses durant l'été, 
    ce qui justifie une planification renforcée sur le réseau Vitalis en juillet.
    """)

st.warning("⚠️ Données fictives à usage de démonstration technique pour le GIP Collectif Médiation.")