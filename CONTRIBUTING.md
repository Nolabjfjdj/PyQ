# Contribuer à PyQ

## Préparer l'environnement

PyQ nécessite Python 3.10 ou plus récent pour être exécuté depuis les sources.

    python -m pip install -e .

## Vérifier les changements

Lance la suite complète, qui couvre le runtime, la CLI, les imports et tous les exemples PyQ :

    python -m unittest discover -s tests -v

Vérifie aussi les distributions :

    python -m pip install build
    python -m build

## Modifications du langage

PyQ possède son propre lexer, parser, AST et interpréteur. Les programmes .pyq ne doivent pas être convertis en code Python. Pour une modification de syntaxe ou de comportement, ajoute ou adapte un test PyQ et mets à jour documentation.md si la fonctionnalité visible change.

Les nouvelles fonctions natives doivent valider leurs types et leur nombre d'arguments, et convertir les erreurs utilisateur en erreurs PyQ compréhensibles.

## Pull requests

Décris le comportement modifié, les cas couverts et les commandes de vérification exécutées. Ne change pas la version de publication sans coordination avec le mainteneur.
