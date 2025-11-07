import os
from pyproj import Transformer
import json

# On stocke tous les noms de dossier où il y a des fichiers .asc
folder = {
"La Réunion" : r"alti_La_Réunion\BDALTIV2_2-0_25M_ASC_RGR92UTM40S-REUN89_D974_2023-09-05\BDALTIV2\1_DONNEES_LIVRAISON_2023-10-00029\BDALTIV2_MNT_25M_ASC_RGR92UTM40S_REUN89_D974",
"Pyrénées" : r"Altimetrie_data_Pyrenees"
}

# Pour la conversion géomatique :
transformers_by_region = {
    "La Réunion" : "EPSG:2975", 
    "Pyrénées"   : "EPSG:2154"
}
with open("transformers_by_region.json", "w") as f:
    json.dump(transformers_by_region, f, indent=4)


# On essayer de créer un dictionnaire data dans lequel on va stocker pour clé (nom de fichier) : 
## la latitude, la longitude qu'il couvre et l'ensemble des premières lignes du header
data = {}
for region in folder :
    directory_path = folder[region]
    for filename in os.listdir(directory_path):
        file_path = os.path.join(directory_path, filename)
        with open(file_path, 'r') as file : 
            lines = file.readlines()
            header = {}
            for line in lines[:6]:
                key, value = line.strip().split()
                header[key] = float(value) if '.' in value else int(value)
            nrows, ncols = header['nrows'], header['ncols']
            xllcorner, yllcorner = header['xllcorner'], header['yllcorner']
            cellsize = header['cellsize']
            header['file_path'] = file_path
            header['region'] = region
            
            # Calcul des coins
            x_min = xllcorner
            y_min = yllcorner
            x_max = xllcorner + ncols * cellsize
            y_max = yllcorner + nrows * cellsize
            
            # Transformation en lon/lat
            transformer = Transformer.from_crs(transformers_by_region[region], "EPSG:4326", always_xy=True)       
            long_min, lat_min = transformer.transform(x_min, y_min)
            long_max, lat_max = transformer.transform(x_max, y_max)
            
            # Stockage dans le dictionnaire
            header['long_min'] = long_min
            header['lat_min'] = lat_min
            header['long_max'] = long_max
            header['lat_max'] = lat_max
            data[filename] = header            


with open("donnees_fichier.json", "w") as f:
    json.dump(data, f, indent=4)


