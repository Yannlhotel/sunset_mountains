import streamlit as st
import numpy as np
import pandas as pd
import pydeck as pdk

st.set_page_config(page_title="Carte 3D + Cube", layout="wide")

st.title("🗺️ Carte 3D avec Terrain + Cube 3D (PyDeck)")
st.write("Démonstration montrant comment superposer un objet 3D sur une carte.")

# ----------------------------------------------------------
# --- Exemple : modèle d'élévation fictif ---
# ----------------------------------------------------------
size = 120
x = np.linspace(0, 1, size)
y = np.linspace(0, 1, size)
X, Y = np.meshgrid(x, y)
Z = 200 * np.sin(3 * X) * np.cos(3 * Y)  # relief factice

df = pd.DataFrame({
    "lat": Y.flatten() * 0.01 + 43.6,
    "lon": X.flatten() * 0.01 + 1.44,
    "elevation": Z.flatten()
})

# ----------------------------------------------------------
# --- Cube 3D via SolidPolygonLayer ---
# ----------------------------------------------------------
# Centre du cube
cube_lat = df["lat"].mean()
cube_lon = df["lon"].mean()

cube_size = 0.002  # taille en degrés ≈ ~200 m
cube_height = 150  # hauteur du cube en mètres

# Coordonnées du cube (base)
cube_polygon = [
    [cube_lon - cube_size, cube_lat - cube_size],
    [cube_lon - cube_size, cube_lat + cube_size],
    [cube_lon + cube_size, cube_lat + cube_size],
    [cube_lon + cube_size, cube_lat - cube_size],
]

cube_layer = pdk.Layer(
    "SolidPolygonLayer",
    data=[{
        "polygon": cube_polygon,
        "elevation": cube_height
    }],
    get_polygon="polygon",
    get_fill_color=[200, 30, 30, 200],  # rouge transparent
    extruded=True,
    get_elevation="elevation",
    pickable=True,
)

# ----------------------------------------------------------
# --- Terrain Layer ---
# ----------------------------------------------------------
terrain_layer = pdk.Layer(
    "TerrainLayer",
    data=df,
    elevation_band=[df["elevation"].min(), df["elevation"].max()],
    elevation_scale=5,
    texture=None,
)

# ----------------------------------------------------------
# --- Vue ---
# ----------------------------------------------------------
view_state = pdk.ViewState(
    latitude=df["lat"].mean(),
    longitude=df["lon"].mean(),
    zoom=12,
    pitch=60,
    bearing=30,
)

# ----------------------------------------------------------
# --- Assemblage ---
# ----------------------------------------------------------
r = pdk.Deck(
    layers=[terrain_layer, cube_layer],
    initial_view_state=view_state,
    map_style=None,
    tooltip={"text": "Cube 3D – hauteur: 150 m"}
)

st.pydeck_chart(r)
