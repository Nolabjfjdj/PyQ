# PyQ

> **PyQ** est un langage de programmation indépendant, francophone et interprété, créé par **LaBanane415**.

PyQ propose une manière de programmer inspirée de Python, mais avec une syntaxe pensée pour le français.

PyQ possède sa propre syntaxe, son lexer, son parser, son AST et son interpréteur.

Python est actuellement utilisé pour développer l'interpréteur de PyQ. Les programmes PyQ ne sont pas transformés en fichiers Python.

## Pourquoi PyQ ?

PyQ a été créé avec une idée simple :

> Et si on pouvait programmer avec une syntaxe proche de Python, mais entièrement adaptée au français ?

Par exemple :

Python :

    if age >= 18:
        print("Majeur")

PyQ :

    si age >= 18:
        afficher("Majeur")

L'objectif de PyQ est de rendre certains concepts de programmation plus accessibles aux francophones tout en construisant un véritable langage de programmation indépendant.

## Fonctionnalités

PyQ prend actuellement en charge :

- Variables
- Chaînes de caractères
- Nombres entiers et décimaux
- Valeur `nul`
- Opérations mathématiques
- Fonctions trigonométriques `sinus()`, `cosinus()` et `tangente()`
- Fonctions `logarithme()`, `exponentielle()`, `degres()` et `radians()`
- Priorité des opérations
- Parenthèses
- Modulo `%`
- Division entière `//`
- Puissance `**`
- Affectations composées
- Booléens `vrai` et `faux`
- Comparaisons
- Opérateurs logiques `et`, `ou` et `non`
- Opérateurs d'appartenance `dans` et `pas dans`
- Opérateurs d'identité `est` et `n'est pas`
- Conditions `si`, `sinon` et `sinon si`
- Expressions conditionnelles `valeur si condition sinon autre_valeur`, évaluées de façon paresseuse
- Priorité logique de `non`, `et` et `ou` alignée sur Python, avec court-circuit
- Blocs avec indentation
- Boucles `tantque`
- Boucles `pour`
- Déballage de cibles simples, imbriquées et étoilées dans les boucles `pour`
- Blocs `sinon` après les boucles `pour` et `tantque`, exécutés uniquement quand la boucle se termine sans `interrompre`
- `interrompre`
- `continuer`
- Listes
- Listes imbriquées
- Déballage `*` dans les affichages de listes, tuples et ensembles, et `**` dans les dictionnaires
- Affectations en chaîne `a = b = valeur`, avec évaluation unique de la valeur affectée
- Opérateurs d'affectation augmentée en place pour les listes, ensembles et dictionnaires, avec conservation des alias
- Affectations augmentées sur des index et clés, y compris les index imbriqués
- Compréhensions de listes, ensembles et dictionnaires avec plusieurs clauses `pour` et filtres `si`
- Plusieurs filtres `si` peuvent suivre une clause `pour` dans une compréhension
- Constructeurs `liste()`, `tuple()` et `dictionnaire()`
- Fonctions de collections `enumerer()` avec index de départ, `trier()` et `inverser()`
- Tests logiques de collections avec `tous()` et `au_moins_un()`
- Dictionnaires
- Dictionnaires imbriqués
- Accès et modification des éléments
- Indexation
- Tranches
- Méthodes de listes
- Méthodes de chaînes, nettoyage, découpage avancé et remplissage du texte
- Chaînes formatées avec expressions, conversions `!s`/`!r`/`!a`, formatage numérique et accolades échappées
- Littéraux d'octets ASCII `b"..."`, indexation et tranches
- Opérateurs binaires `&`, `|`, `^`, `<<`, `>>` et `~`, avec leurs priorités d'exécution
- Fonctions
- Paramètres positionnels uniquement (`/`), paramètres nommés uniquement (`*`), valeurs par défaut, `*args` et `**kwargs`
- Expansion d'arguments avec `fonction(*valeurs, **options)`
- Portées locales
- Valeurs de retour avec `retourner`
- Fonctions utilisées dans des expressions
- Fonctions anonymes avec `anonyme(paramètres): expression`
- Classes et instances avec `classe`
- Attributs d'objets et méthodes d'instance
- Héritage simple et redéfinition de méthodes
- Attributs de classe et inspection des relations d'héritage
- Appels aux méthodes parentes avec `super()`
- Méthodes statiques sans paramètre `self` automatique
- Méthodes de classe avec réception automatique de la classe
- Itérateurs avec `iterer()` et `suivant()`
- Propriétés calculées avec accesseurs de lecture et d'écriture
- Fonctions d'ordre supérieur `transformer()`, `filtrer()`, `reduire()` et `appliquer()`
- Commentaires avec `#`
- Ensembles avec suppression automatique des doublons
- Opérations d'union, d'intersection et de différence
- Conversions natives avec `texte()`, `entier()`, `decimal()` et `booleen()`
- Identification des types avec `type_de()`
- Vérification des types avec les fonctions `est_*`
- Méthodes avancées de listes
- Méthodes avancées de dictionnaires
- Assertions avec `affirmer()` et vérification de parité avec `est_pair()` et `est_impair()`
- Calculs numériques `quotient_reste()`, `moyenne()`, `mediane()` et `etendue()`
- Théorie des nombres avec `pgcd()`, `ppcm()`, `puissance_modulaire()`, `est_premier()`, `diviseurs()` et `nombres_premiers()`
- Lecture et écriture JSON avec `lire_json()`, `écrire_json()`, `json_texte()` et `lire_json_texte()`
- Fonctions aléatoires `aleatoire()`, `aleatoire_entier()`, `choisir()` et `melanger()`
- Gestion des fichiers et dossiers avec `chemin_existe()`, `creer_dossier()`, `lister_fichiers()` et les fonctions de chemins
- Utilitaires de collections `zipper()`, `aplatir()`, `regrouper()`, `premier()` et `dernier()`
- Dates et heures avec `date_actuelle()`, `heure_actuelle()`, `formater_date()`, `ajouter_jours()` et `difference_jours()`

- Gestion des erreurs avec `essayer`, `sauf` et `enfin`
- Messages d'erreur d'exécution avec numéro de ligne

## Installation

### Windows

Télécharge `PyQ-Setup-1.0.0-windows-x64.exe` depuis la [Release PyQ 1.0.0](https://github.com/Nolabjfjdj/PyQ/releases/tag/v1.0.0), puis lance l'installateur. Il place `pyq.exe` dans le profil Windows et ajoute son dossier au `PATH` utilisateur. Python n'est pas nécessaire pour cet exécutable.

Ferme puis rouvre le terminal, puis vérifie l'installation :

    pyq --version

Exécute un programme PyQ depuis son dossier :

    pyq start.pyq

La commande fonctionne aussi avec un chemin relatif ou absolu :

    pyq exemples/bonjour.pyq

### Depuis les sources

Python 3.10 ou plus récent est nécessaire pour lancer PyQ depuis le dépôt :

    python pyq.py exemples/bonjour.pyq

Pour installer la commande dans l'environnement Python actif :

    python -m pip install .
    pyq exemples/bonjour.pyq

## Premier programme

Crée un fichier appelé `bonjour.pyq` :

    afficher("Bonjour le monde !")

Puis exécute-le avec la commande installée :

    pyq bonjour.pyq

Depuis les sources, tu peux aussi le lancer avec :

    python pyq.py bonjour.pyq

## Documentation

La documentation complète de PyQ explique le langage progressivement, avec des exemples et des explications sur son fonctionnement.

**[→ Lire la documentation complète](documentation.md)**

Consulte aussi le [journal des modifications](CHANGELOG.md) pour découvrir les nouveautés de chaque version.

Les [notes de publication 1.0.0](RELEASE_NOTES_1.0.0.md) résument les changements de cette version. Les [instructions de contribution](CONTRIBUTING.md) décrivent les vérifications à lancer.

La documentation contient notamment :

- Les bases du langage
- Les variables
- Les types de données
- Les calculs
- Les conditions
- Les boucles
- Les listes
- Les dictionnaires
- Les chaînes de caractères
- Les fonctions
- Les opérateurs
- Les erreurs
- La gestion des erreurs
- La syntaxe complète de PyQ
- Le fonctionnement interne du langage

## Structure du projet

    PyQ/
    ├── README.md
    ├── documentation.md
    ├── LICENSE
    ├── pyq.py
    ├── exemples/
    │   ├── bonjour.pyq
    │   ├── nom.pyq
    │   ├── calcul.pyq
    │   ├── comparaisons.pyq
    │   ├── booleens.pyq
    │   ├── conditions.pyq
    │   ├── sinon.pyq
    │   ├── sinon_si.pyq
    │   ├── tantque.pyq
    │   ├── pour.pyq
    │   ├── interrompre_continuer.pyq
    │   ├── logique.pyq
    │   ├── listes.pyq
    │   ├── methodes_listes.pyq
    │   ├── dictionnaires.pyq
    │   ├── fonctions.pyq
    │   ├── commentaires.pyq
    │   ├── decimaux.pyq
    │   ├── nul.pyq
    │   ├── modulo.pyq
    │   ├── division_entiere.pyq
    │   ├── puissance.pyq
    │   ├── affectations.pyq
    │   ├── appartenance.pyq
    │   ├── identite.pyq
    │   ├── slicing.pyq
    │   ├── methodes_chaines.pyq
    │   ├── essayer_sauf_enfin.pyq
    │   ├── methodes_de_classe.pyq
    │   ├── proprietes_modifiables.pyq
    │   └── stress_test.pyq
    └── pyq/
        ├── __init__.py
        ├── lexer.py
        ├── parser.py
        ├── ast.py
        └── interpreter.py

## Fonctionnement

PyQ suit une architecture classique de langage interprété :

    Programme .pyq
          ↓
        Lexer
          ↓
        Tokens
          ↓
        Parser
          ↓
         AST
          ↓
      Interpréteur
          ↓
        Résultat

Le lexer analyse le code source et produit des tokens.

Le parser transforme ces tokens en structure logique.

L'AST représente cette structure sous forme d'objets.

Enfin, l'interpréteur exécute directement cette structure.

PyQ n'est donc pas simplement un programme qui traduit du code PyQ en Python.

## Version actuelle

**PyQ 1.0.0**

Cette version stabilise les fonctionnalités du langage, la commande `pyq`, l'installation Windows et la distribution Python. La syntaxe reste propre à PyQ : le projet n'essaie pas d'exécuter toute la syntaxe de Python.

## Différences et limites

PyQ utilise Python pour exécuter son interpréteur. Le code `.pyq` est analysé par le lexer et le parser de PyQ, puis exécuté depuis son propre AST ; il n'est pas converti en code Python.

PyQ n'est pas compatible avec l'ensemble de Python. Les mots-clés, les règles de syntaxe et les fonctions disponibles sont ceux documentés dans ce dépôt. `importer` charge des fichiers PyQ, et ne fournit pas les imports de modules Python. La bibliothèque standard de PyQ est constituée des fonctions intégrées documentées ici ; les bibliothèques Python externes ne sont pas directement accessibles depuis les programmes PyQ.

Le lanceur installé depuis le paquet Python nécessite Python 3.10 ou plus récent. L'installateur Windows distribue un exécutable autonome et n'exige pas une installation Python séparée.

## Auteur

**LaBanane415**

Développement :

**Nolabjfjdj**

## Licence

PyQ est distribué sous licence MIT.

**[→ Consulter la licence complète](LICENSE)**

## Documentation complète

**[→ Apprendre PyQ et consulter la référence du langage](documentation.md)**
