# PI2-team166-NDA

## Phase 4 — Pipeline de traitement des observations de Nançay

La pipeline convertit les fichiers CDF du réseau décamétrique de Nançay en spectrogrammes PNG de 1 200 × 500 pixels. Elle réutilise le convertisseur de la phase 2.

**Les prédictions sont simulées.** Les fonctions `detecter_yolo` et `classifier_clip` renvoient des valeurs fixes pour tester les exports. Les boîtes et les scores ne correspondent à aucune détection scientifique.

## Lancer un essai

Depuis la racine du dépôt, avec Python 3.10 et un fichier CDF local contenant les variables `Epoch`, `Frequency`, `RR` et `LL`, remplacer le chemin d’exemple par celui du fichier.

```sh
python -m pip install -r "Phase 4/requirements.txt"
python "Phase 4/pipeline.py" "chemin/observation.cdf" "essai" --simulation
```

Le premier argument accepte aussi un dossier de CDF. Choisir un nouveau dossier de sortie à chaque lancement. Les sous-dossiers des observations sont conservés.

- `spectrogrammes/` contient les images issues des mesures.
- `annotations/` contient les copies marquées « SIMULATION ».
- `simulation.csv` contient les décisions CLIP simulées pour les types II et III et une ligne par boîte YOLO. Les coordonnées sont en pixels depuis le coin supérieur gauche. Les erreurs sont consignées par fichier.

## Interface locale

Après installation des dépendances de la phase 4, lancer depuis la racine du dépôt

```sh
python "Phase 4/interface.py"
```

Garder le terminal ouvert. Le navigateur ouvre une adresse locale privée. Si un essai est disponible dans `Phase 4/essai` avec un CSV et ses PNG, la première observation est affichée au démarrage. Sinon, importer un CDF à la fois (1 Gio maximum). Les sorties restent dans `Phase 4/resultats` après fermeture. Arrêter le serveur avec Ctrl+C. Garder les observations et les résultats hors de Git.

La vue Mesures affiche le spectrogramme. La vue Annotations et les cartes CLIP et YOLO sont simulées. L’interface lit le CSV de la pipeline. Pour intégrer les futurs modèles, adapter les fonctions de pipeline.py en conservant les colonnes attendues. Avant toute exploitation scientifique, distinguer les modes réel et simulé pour chaque modèle dans le CSV, les images et l’interface.
