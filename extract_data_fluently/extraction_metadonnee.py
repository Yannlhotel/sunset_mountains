from bs4 import BeautifulSoup
import re

html_path = "alti_La_Réunion/BDALTIV2_2-0_25M_ASC_RGR92UTM40S-REUN89_D974_2023-09-05/BDALTIV2/2_METADONNEES_LIVRAISON_2023-10-00029/BDALTIV2_MNT_25M_ASC_RGR92UTM40S_REUN89_D974/IGNF_BDALTIr_2-0_ASC_25M_RGR92UTM40S_REUN89_D974.html"

with open(html_path, "r", encoding="utf-8", errors="ignore") as f:
    soup = BeautifulSoup(f, "html.parser")

# Trouver la section <h5> "Etendue géographique"
target_h5 = None
for h5 in soup.find_all("h5"):
    txt = h5.get_text().strip().lower()
    if "etendue" in txt and "géograph" in txt:
        target_h5 = h5
        break

if not target_h5:
    print("⚠️ Section 'Étendue géographique' non trouvée")
else:
    # On récupère tout le contenu suivant ce <h5> jusqu'à la prochaine balise <h5> ou <div>
    content = []
    for sibling in target_h5.next_siblings:
        if getattr(sibling, "name", None) in ["h5", "div"]:
            break
        if hasattr(sibling, "get_text"):
            content.append(sibling.get_text(" ", strip=True))

    section_text = " ".join(content)
    print("🔍 Texte brut trouvé :", repr(section_text[:500]))  # Affiche les 500 premiers caractères

    # Recherche de nombres flottants
    values = re.findall(r"[-+]?\d*\.\d+|\d+", section_text)
    if len(values) >= 4:
        bbox = {
            "west": float(values[0]),
            "east": float(values[1]),
            "south": float(values[2]),
            "north": float(values[3]),
        }
        print("✅ Emprise géographique :", bbox)
    else:
        print("⚠️ Toujours aucune coordonnée détectée. Voici le texte extrait pour diagnostic :")
        print(section_text)
