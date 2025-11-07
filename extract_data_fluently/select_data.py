import os
import numpy as np
import pandas as pd
import json
import webbrowser
import folium
from pyproj import Transformer
# On va maintenant créer une fonction permettant d'aller chercher directement les informations 
# d'altitude dans le bon dossier car au dictionnaire "donnees_fichier.json"

with open('donnees_fichier.json', 'r') as f:
    données_dic = json.load(f)
print(données_dic['BDALTIV2_25M_FXX_0700_6250_MNT_LAMB93_IGN69.asc'])
def get_filename_latlong_choice(
        area_selected: tuple, 
        show_map: bool = False
):
    lat_min, long_min, lat_max, long_max = area_selected 
    selected_files = []
    for file in données_dic.keys():
        file_info = données_dic[file]
        if not (file_info['lat_max'] < lat_min or
                file_info['lat_min'] > lat_max or
                file_info['long_max'] < long_min or
                file_info['long_min'] > long_max):
            selected_files.append(file)
    if show_map:
        show_selected_area_and_file_on_map(area_selected= area_selected,
                                   selected_files=selected_files)
    return selected_files

def show_selected_area_and_file_on_map(
        area_selected: tuple, 
        selected_files: list
):  
    lat_min, long_min, lat_max, long_max = area_selected 
    # Créer une carte centrée sur la zone
    m = folium.Map(location=[(lat_min + lat_max) / 2, (long_min + long_max) / 2], zoom_start=10)

    # Dessiner un rectangle pour la zone d'intérêt
    folium.Rectangle(
        bounds=[[lat_min, long_min], [lat_max, long_max]],
        color='blue',
        fill=True,
        fill_color='blue',
        fill_opacity=0.7,
        weight=2
    ).add_to(m)

    # Ajouter des marqueurs pour les coins de la zone
    folium.Marker(location=[lat_min, long_min], popup='Coin bas-gauche').add_to(m)
    folium.Marker(location=[lat_max, long_min], popup='Coin haut-gauche').add_to(m)
    folium.Marker(location=[lat_min, long_max], popup='Coin bas-droite').add_to(m)
    folium.Marker(location=[lat_max, long_max], popup='Coin haut-droite').add_to(m)

    for file in selected_files:
        file_info = données_dic[file]
        long_min = file_info['long_min']
        lat_min  = file_info['lat_min']
        long_max = file_info['long_max']
        lat_max  = file_info['lat_max']
        folium.Rectangle(
            bounds=[[lat_min, long_min], [lat_max, long_max]],
            color='black',
            fill=True,
            fill_color='black',
            fill_opacity=0.4,
            weight=2
        ).add_to(m)

    # Sauvegarder la carte dans un fichier HTML
    m.save('carte_superposition.html')

    # Ouvrir automatiquement la carte dans le navigateur
    webbrowser.open('carte_superposition.html')





def extract_alti_data_from_selected_files(area_selected, selected_files, données_dic):
    """
    Extrait les altitudes d'une zone géographique à partir de plusieurs fichiers ASCII Grid.
    Tous les fichiers sont transformés si nécessaire dans leur projection locale, et la zone
    demandée est définie en lat/lon (WGS84).

    Args:
        area_selected: tuple (lat_min, lon_min, lat_max, lon_max)
        selected_files: liste de fichiers à traiter
        données_dic: dictionnaire contenant les métadonnées de chaque fichier

    Returns:
        DataFrame pandas avec :
        - index = coordonnées Y (Northing)
        - colonnes = coordonnées X (Easting)
        - valeurs = altitude
    """
    # Retranscrire le tuple area
    lat_min, lon_min, lat_max, lon_max = area_selected

    # Charger projections par région
    with open("transformers_by_region.json", "r", encoding="utf-8") as f:
        transformers_by_region = json.load(f)
    
    # Initialiser le DataFrame final de la zone souhaitée
    df_area = pd.DataFrame()

    # On assumera que cellsize est toujours de 25 et qu'on traite que des données des Pyrénées
    transformer = Transformer.from_crs("EPSG:4326", transformers_by_region['Pyrénées'], always_xy=True)
    area_x_min, area_y_min = transformer.transform(lon_min, lat_min)
    area_x_max, area_y_max = transformer.transform(lon_max, lat_max)

    # Pour chaque fichier, nous allons extraire la partie du fichier qui est inclue dans l'area
    for filename in selected_files:
        file_info = données_dic[filename]

        # Récupération des données utiles
        file_path = file_info['file_path']
        region = file_info['region']
        xll = file_info['xllcorner']
        yll = file_info['yllcorner']
        ncols = file_info['ncols']
        nrows = file_info['nrows']
        cellsize = file_info['cellsize']

        # Transformer → projection locale selon 
        transformer = Transformer.from_crs("EPSG:4326", transformers_by_region[region], always_xy=True)
        area_x_min, area_y_min = transformer.transform(lon_min, lat_min)
        area_x_max, area_y_max = transformer.transform(lon_max, lat_max)

        # Infos fichier        
        x_max_file = xll + ncols * cellsize
        y_max_file = yll + nrows * cellsize

        # Vérifier intersection
        if (area_x_max < xll or area_x_min > x_max_file or
            area_y_max < yll or area_y_min > y_max_file):
            print(f"[WARNING] Fichier hors zone demandée : {filename}")
            continue

        # Calcul intersection bbox
        x_start = max(area_x_min, xll)
        x_end   = min(area_x_max, x_max_file)
        y_start = max(area_y_min, yll)
        y_end   = min(area_y_max, y_max_file)

        # Conversion coordonnées → indices dans le raster
        col_start = int((x_start - xll) / cellsize)
        col_end   = int((x_end - xll) / cellsize)
        row_end   = int((y_max_file - y_start) / cellsize)
        row_start = int((y_max_file - y_end) / cellsize)

        # Lecture ASCII Grid
        data_full = pd.read_csv(file_path, skiprows=6, sep=r'\s+', header=None)

        # Coordonnées locales complètes
        x_coords = xll + np.arange(data_full.shape[1]) * cellsize
        y_coords = yll + np.arange(data_full.shape[0]) * cellsize

        # Restreindre à la sous-zone
        x_coords = x_coords[col_start:col_end]
        y_coords = y_coords[row_start:row_end]

        # Créer la grille (pour transformation complète)
        X, Y = np.meshgrid(x_coords, y_coords)

        # Reprojection en WGS84
        transformer_back = Transformer.from_crs(transformers_by_region[region], "EPSG:4326", always_xy=True)
        lon_coords, lat_coords = transformer_back.transform(X, Y)

        # Moyenne 1D par ligne/colonne
        lon_mean = np.mean(lon_coords, axis=0)
        lat_mean = np.mean(lat_coords, axis=1)

        # Extraire sous-matrice
        data_sub = data_full.iloc[row_start:row_end, col_start:col_end]

        # Affecter index/colonnes
        data_sub.index = np.round(lat_mean[::-1], 6)  # inversé pour Nord→Sud
        data_sub.columns = np.round(lon_mean, 6)
        print(data_sub)
    print(f"[INFO] Fusion terminée. Taille finale : {df_area.shape}")
    return df_area



long_min = 2.599946510292674
lat_min  = 43.02537518644565
long_max = 2.750021853621535
lat_max  = 43.048001703072214
area_selected = (lat_min, long_min, lat_max, long_max)
selected_files = get_filename_latlong_choice(area_selected, show_map=True)
print(selected_files)
df = extract_alti_data_from_selected_files(area_selected, selected_files, données_dic)
print(df)