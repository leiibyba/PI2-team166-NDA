"""Pipeline NDA. Les adaptateurs de démonstration produisent des valeurs fictives."""
import argparse
import csv
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Phase 2"))
from convertir_2024 import convert


def detecter_yolo(image):
    """Boîtes de type II en pixels (x1, y1, x2, y2, confiance), origine en haut à gauche."""
    return [(320, 80, 460, 420, 0.85)]


def classifier_clip(image):
    """Deux décisions indépendantes, chacune avec son score de présence."""
    return {"II": (True, 0.85), "III": (False, 0.15)}


def traiter(source, relatif, sortie):
    png = relatif.with_suffix(".png")
    spectre = sortie / "spectrogrammes" / png
    convert(source, spectre)
    boites = detecter_yolo(spectre)
    classes = classifier_clip(spectre)
    annotation = sortie / "annotations" / png
    annotation.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(spectre) as original:
        image = original.convert("RGB")
    dessin = ImageDraw.Draw(image)
    for x1, y1, x2, y2, score in boites:
        dessin.rectangle((x1, y1, x2, y2), outline="lime", width=3)
        dessin.text((x1, y1 - 15), f"II {score:.2f}", fill="lime")
    dessin.rectangle((0, 0, 210, 24), fill="red")
    dessin.text((8, 6), "SIMULATION - TEST PIPELINE", fill="white")
    image.save(annotation)
    for boite in boites or [(None,) * 5]:
        yield [str(relatif), "simulation", "ok", *classes["II"], *classes["III"], *boite, ""]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Fichier CDF ou dossier")
    parser.add_argument("sortie", type=Path, help="Nouveau dossier de résultats")
    parser.add_argument("--simulation", action="store_true", required=True)
    args = parser.parse_args()
    base = args.source
    if base.is_file():
        fichiers = [base] if base.suffix.lower() == ".cdf" else []
        base = base.parent
    else:
        fichiers = sorted(p for p in base.rglob("*.cdf") if not p.name.startswith("."))
    if not fichiers:
        parser.error("Aucun fichier CDF trouvé")
    if args.sortie.exists():
        parser.error("Choisir un nouveau dossier pour préserver les résultats précédents")
    args.sortie.mkdir(parents=True)
    erreurs = 0
    with (args.sortie / "simulation.csv").open("w", encoding="utf-8-sig", newline="") as fichier:
        csv_out = csv.writer(fichier, delimiter=";")
        csv_out.writerow(["cdf", "mode", "statut", "clip_II", "score_II", "clip_III",
                          "score_III", "x1", "y1", "x2", "y2", "score_yolo_II", "erreur"])
        for source in fichiers:
            relatif = source.relative_to(base)
            try:
                csv_out.writerows(traiter(source, relatif, args.sortie))
            except Exception as erreur:
                erreurs += 1
                csv_out.writerow([str(relatif), "simulation", "erreur", *([None] * 9), str(erreur)])
    print(f"Simulation : {len(fichiers) - erreurs}/{len(fichiers)} fichiers traités")
    return int(erreurs > 0)


if __name__ == "__main__":
    raise SystemExit(main())
