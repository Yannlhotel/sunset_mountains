import streamlit as st
import numpy as np
import pandas as pd
import pydeck as pdk
import rasterio
from rasterio.warp import transform

st.set_page_config(page_title="Montagnes IGN en 3D", layout="wide")

st.title("🏔️ Montagnes IGN en 3D (GridCellLayer)")
st.write("Visualisation fidèle du MNT IGN BD ALTI 25 m à partir d’un fichier .ASC")

# ----------------------------------------------------------
# 1. Chemin correct
ASC_PATH = "streamlit_app\BDALTIV2_25M_FXX_0325_6250_MNT_LAMB93_IGN69.asc"

# ----------------------------------------------------------
# 2. Chargement du MNT
with rasterio.open(ASC_PATH) as src:
    elevation = src.read(1)
    transform0 = src.transform
    nodata = src.nodata
    res = src.res  # taille des pixels (25 x 25 m)

elevation = np.where(elevation == nodata, np.nan, elevation)

# ----------------------------------------------------------
# 3. Conversion Lambert 93 → WGS84
rows, cols = np.indices(elevation.shape)
xs, ys = rasterio.transform.xy(transform0, rows, cols)

xs = np.array(xs).flatten()
ys = np.array(ys).flatten()
elev = elevation.flatten()

lats, lons = transform("EPSG:2154", "EPSG:4326", xs, ys)

df = pd.DataFrame({
    "lat": lats,
    "lon": lons,
    "elevation": elev
}).dropna()

# ----------------------------------------------------------
# 4. GridCellLayer : rendu 3D propre
layer = pdk.Layer(
    "GridCellLayer",
    data=df,
    get_position=["lon", "lat"],
    get_elevation="elevation",
    cell_size=25,           # résolution de ton MNT
    elevation_scale=1.2,    # accentuation visuelle
    extruded=True,
    pickable=False,
    get_fill_color=[200, 200, 200],  # gris montagne
)

# ----------------------------------------------------------
# 5. Vue
view_state = pdk.ViewState(
    latitude=df["lat"].mean(),
    longitude=df["lon"].mean(),
    zoom=11,
    pitch=65,
    bearing=20,
)

deck = pdk.Deck(
    layers=[layer],
    initial_view_state=view_state,
    map_style="mapbox://styles/mapbox/light-v11"
)

st.pydeck_chart(deck)
