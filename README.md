# PyQ

> **PyQ** est un langage de programmation indépendant, francophone et interprété, créé par **LaBanane415**.

PyQ propose une manière de programmer inspirée de Python, mais avec une syntaxe pensée pour le français.

PyQ possède sa propre syntaxe, son lexer, son parser, son AST et son interpréteur.

Python est actuellement utilisé pour développer l'interpréteur de PyQ. Les programmes PyQ ne sont pas transformés en fichiers Python.

## ✨ Pourquoi PyQ ?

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

## 🚀 Fonctionnalités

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
- Blocs avec indentation
- Boucles `tantque`
- Boucles `pour`
- `interrompre`
- `continuer`
- Listes
- Listes imbriquées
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
- Fonctions
- Paramètres de fonctions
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
- Assertions avec `affirmer()` et vérification de parité avec `est_pair()` et `est_impair()`\n- Calculs numériques `quotient_reste()`, `moyenne()`, `mediane()` et `etendue()`\n- Théorie des nombres avec `pgcd()`, `ppcm()`, `puissance_modulaire()`, `est_premier()`, `diviseurs()` et `nombres_premiers()`\n- Lecture et écriture JSON avec `lire_json()`, `écrire_json()`, `json_texte()` et `lire_json_texte()`\n- Fonctions aléatoires `aleatoire()`, `aleatoire_entier()`, `choisir()` et `melanger()`\n- Gestion des fichiers et dossiers avec `chemin_existe()`, `creer_dossier()`, `lister_fichiers()` et les fonctions de chemins\n- Utilitaires de collections `zipper()`, `aplatir()`, `regrouper()`, `premier()` et `dernier()`\n- Dates et heures avec `date_actuelle()`, `heure_actuelle()`, `formater_date()`, `ajouter_jours()` et `difference_jours()`\n\n- Gestion des erreurs avec `essayer`, `sauf` et `enfin`
- Messages d'erreur d'exécution avec numéro de ligne

## 📦 Installation

### Windows

Télécharge l'artefact **PyQ-Windows-Installer** depuis les [builds Windows](https://github.com/Nolabjfjdj/PyQ/actions/workflows/windows-build.yml), décompresse le ZIP et lance `PyQ-Setup-0.9.0-windows-x64.exe`. L'installateur place `pyq.exe` dans le profil Windows et ajoute le dossier au `PATH` utilisateur. Les versions publiées seront aussi disponibles dans [Releases](https://github.com/Nolabjfjdj/PyQ/releases).

Ferme puis rouvre le terminal, puis vérifie l'installation :

    pyq --version

Exécute un programme PyQ depuis son dossier :

    pyq start.pyq

La commande fonctionne aussi avec un chemin relatif ou absolu :

    pyq exemples/bonjour.pyq

### Depuis les sources

Python 3.10 ou plus récent est nécessaire pour lancer PyQ sans l'exécutable :

    python pyq.py exemples/bonjour.pyq

## 🧪 Premier programme

Crée un fichier appelé `bonjour.pyq` :

    afficher("Bonjour le monde !")

Puis exécute-le avec la commande installée :

    pyq bonjour.pyq

Depuis les sources, tu peux aussi le lancer avec :

    python pyq.py bonjour.pyq

## 📚 Documentation

La documentation complète de PyQ explique le langage progressivement, avec des exemples et des explications sur son fonctionnement.

**[→ Lire la documentation complète](documentation.md)**

Consulte aussi le [journal des modifications](CHANGELOG.md) pour découvrir les nouveautés de chaque version.**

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

## 📁 Structure du projet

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

## 🧠 Fonctionnement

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

## 🎯 Objectif

PyQ est actuellement en développement.

L'objectif est de construire progressivement un langage de programmation francophone complet, avec une syntaxe cohérente et suffisamment de fonctionnalités pour créer de véritables programmes.

À long terme, le projet pourra évoluer avec notamment :

- davantage de types de données
- davantage de structures de contrôle
- des modules
- une bibliothèque standard
- davantage d'outils pour les développeurs
- un environnement d'exécution plus complet

## 📌 Version actuelle

**PyQ 0.9**

PyQ 0.9 continue de renforcer les fondations du langage avec notamment les nombres décimaux, `nul`, les dictionnaires, les méthodes de listes et de chaînes, les tranches, les affectations composées, les opérateurs d'appartenance et d'identité ainsi qu'une gestion plus complète des erreurs.

## 🚀 Prochaine étape

**PyQ 1.0** sera une étape importante du développement du langage.

L'objectif est de continuer à consolider les fonctionnalités existantes et de préparer PyQ à accueillir des programmes de plus en plus complets.

## 👤 Auteur

**LaBanane415**

Développement :

**Nolabjfjdj**

## 📄 Licence

PyQ est distribué sous licence MIT.

**[→ Consulter la licence complète](LICENSE)**

## 📚 Documentation complète

**[→ Apprendre PyQ et consulter la référence du langage](documentation.md)**

Les nouveautés de chaque version sont consignées dans le [journal des modifications](CHANGELOG.md).