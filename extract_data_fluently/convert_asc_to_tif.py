import os
from pathlib import Path
import subprocess

# --- CONFIGURATION ---------------------------------------------------

# Dossier contenant tes fichiers .asc
INPUT_DIR = Path("Altimetrie_data_Pyrenees")

# Nouveau dossier pour les fichiers .tif
OUTPUT_DIR = Path("Alti_Pyr_tiff")

# Crée le dossier de sortie s'il n'existe pas
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------

def convert_asc_to_tif(input_dir: Path, output_dir: Path):
    """
    Convertit tous les fichiers .asc du dossier d'entrée vers .tif avec gdal_translate.
    """
    asc_files = list(input_dir.glob("*.asc"))

    if not asc_files:
        print(f"⚠️ Aucun fichier .asc trouvé dans {input_dir}")
        return

    print(f"🚀 Conversion de {len(asc_files)} fichiers .asc vers .tif...")

    for asc_file in asc_files:
        output_file = output_dir / (asc_file.stem + ".tif")

        cmd = [
            "gdal_translate",
            "-of", "GTiff",
            "-co", "COMPRESS=LZW",  # compression sans perte
            str(asc_file),
            str(output_file)
        ]

        try:
            subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            print(f"✅ {asc_file.name} → {output_file.name}")
        except subprocess.CalledProcessError as e:
            print(f"❌ Erreur sur {asc_file.name} : {e.stderr.decode('utf-8')}")

    print("\n✅ Conversion terminée !")
    print(f"📂 Fichiers TIFF enregistrés dans : {output_dir.resolve()}")


if __name__ == "__main__":
    convert_asc_to_tif(INPUT_DIR, OUTPUT_DIR)
