import pandas as pd
import numpy as np
import os
from pyproj import Transformer

transformer = Transformer.from_crs("EPSG:2975", "EPSG:4326", always_xy=True)

def generate_df_colLatLontAlti(directory_path :str = "alti_La_Réunion/BDALTIV2_2-0_25M_ASC_RGR92UTM40S-REUN89_D974_2023-09-05/BDALTIV2/1_DONNEES_LIVRAISON_2023-10-00029/BDALTIV2_MNT_25M_ASC_RGR92UTM40S_REUN89_D974",
                               output_csv : str = None):
    import pandas as pd
    import numpy as np
    import os
    from pyproj import Transformer

    # Préparer le transformer : RGR92 / UTM40S (Réunion) → WGS84
    transformer = Transformer.from_crs("EPSG:2972", "EPSG:4326", always_xy=True)

    df_all_data = pd.DataFrame()
    headers = {}

    for filename in os.listdir(directory_path):
        file_path = os.path.join(directory_path, filename)
        with open(file_path, 'r') as file:
            lines = file.readlines()
        
        header = {}
        for line in lines[:6]:
            key, value = line.strip().split()
            header[key] = float(value) if '.' in value else int(value)
        headers[filename] = header

        y_min, x_min = header['yllcorner'], header['xllcorner']
        n_y, n_x = header['nrows'], header['ncols']
        step = header['cellsize']
        y_max = y_min + n_y*step
        x_max = x_min + n_x*step

        Y = np.linspace(y_min, y_max, n_y)
        X = np.linspace(x_min, x_max, n_x)
        X_grid = np.array(np.meshgrid(X, Y)).T.reshape(-1, 2)
    
        data = pd.read_csv(file_path, skiprows=6, sep=r'\s+', header=None)

        df_alti = pd.DataFrame({
            'Easting': X_grid[:, 0],
            'Northing': X_grid[:, 1],
            'Altitude': data.values.flatten().astype(np.int16)
        })

        # Transformation Easting/Northing → Longitude/Latitude
        df_alti['Longitude'], df_alti['Latitude'] = transformer.transform(
            df_alti['Easting'].values,
            df_alti['Northing'].values
        )

        df_all_data = pd.concat([df_all_data, df_alti], axis=0, ignore_index=True)
        print(f"Fichier traité : {filename}")
    if output_csv:
    # Export CSV final
        df_all_data.to_csv(output_csv, index=False)
        print("CSV généré avec succès !")
    return df_all_data



def generate_df_ColLongIdxLatValAlti(
        directory_path: str =  "alti_La_Réunion/BDALTIV2_2-0_25M_ASC_RGR92UTM40S-REUN89_D974_2023-09-05/BDALTIV2/1_DONNEES_LIVRAISON_2023-10-00029/BDALTIV2_MNT_25M_ASC_RGR92UTM40S_REUN89_D974",
        output_csv: str = None  ) : 

    dfs = []

    for filename in os.listdir(directory_path):
        file_path = os.path.join(directory_path, filename)
        with open(file_path, 'r') as f:
            lines = f.readlines()

        # lecture header
        header = {}
        for line in lines[:6]:
            key, value = line.strip().split()
            header[key] = float(value) if '.' in value else int(value)

        nrows, ncols = header['nrows'], header['ncols']
        xllcorner, yllcorner = header['xllcorner'], header['yllcorner']
        cellsize = header['cellsize']

        # lire les altitudes
        data = pd.read_csv(file_path, skiprows=6, sep=r'\s+', header=None).values

        # créer les coordonnées projetées
        x_proj = xllcorner + np.arange(ncols) * cellsize
        y_proj = yllcorner + np.arange(nrows) * cellsize

        # transformer en lon/lat
        lon, lat = transformer.transform(
            np.meshgrid(x_proj, y_proj)[0],
            np.meshgrid(x_proj, y_proj)[1]
        )

        # créer le dataframe 2D (index = lat, colonnes = lon)
        df = pd.DataFrame(data=data, index=lat[:,0], columns=lon[0,:])
        dfs.append(df)

    # concaténer si plusieurs fichiers
    df_final = pd.concat(dfs, axis=0)
    if output_csv:
        df_final.to_csv(output_csv)
        print("CSV généré avec succès !")
    return df_final

df = generate_df_ColLongIdxLatValAlti(
    directory_path="Altimetrie_data_Pyrenees",
    output_csv="alti_Pyr_IdxCol_LatLon_ValAlti.csv"
)
print(df.head())

