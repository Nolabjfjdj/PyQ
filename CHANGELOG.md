# Journal des modifications

Les changements notables de PyQ sont répertoriés ici.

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
