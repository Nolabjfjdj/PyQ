# Journal des modifications

Les changements notables de PyQ sont répertoriés ici.

## 1.0.0 — 29 décembre 2026

### Langage et runtime

- Stabilisation du lexer, du parser, de l'AST et de l'interpréteur PyQ.
- Restauration et vérification des méthodes de listes, dictionnaires, tuples et ensembles.
- Couverture des imports PyQ, des imports imbriqués et de la mise en cache des modules.
- Clarification de la gestion des erreurs d'exécution et des sorties de la CLI.

### Tests et distribution

- Ajout de tests d'intégration pour les modules, la CLI et les exemples du dépôt.
- CI sur Python 3.10, 3.11, 3.12 et 3.13.
- Construction et installation vérifiées des distributions source et wheel.
- Version du paquet Python, du runtime et de l'installateur Windows portée à 1.0.0.

### Documentation

- Mise à jour du README et de la référence pour décrire PyQ 1.0.0 et ses différences avec Python.
- Installation Windows documentée avec l'installateur autonome.

## 0.9.0 — 29 décembre 2026

### Commande et installation Windows

- Ajout de la commande `pyq` : `pyq start.pyq` lance directement un programme PyQ.
- Ajout de `pyq --version` et de l'aide `pyq --help`.
- Création d'un exécutable Windows autonome avec PyInstaller et d'un installateur Inno Setup.
- L'installateur ajoute le dossier de PyQ au `PATH` utilisateur, sans modifier l'installation de Python.

### Fiabilité du runtime

- Correction de l'indentation de `execute_IndexAccess` dans `pyq/interpreter.py`, qui empêchait l'import et l'empaquetage de l'interpréteur.
- Ajout de vérifications du build Windows pour l'import du runtime, l'affichage de la version et l'exécution d'un programme `.pyq`.

### Lancement depuis les sources

- `python pyq.py programme.pyq` reste disponible pour lancer PyQ sans installer l'exécutable.
