# Documentation PyQ

Bienvenue dans la documentation officielle de **PyQ**.

PyQ est un langage de programmation indépendant, francophone et interprété, créé par **LaBanane415**.

Son objectif est de proposer une syntaxe inspirée de Python, mais adaptée au français.

Cette documentation présente progressivement les bases du langage, ses principales fonctionnalités et sa syntaxe.

---

# Sommaire

1. [Qu'est-ce que PyQ ?](#quest-ce-que-pyq-)
2. [Installation](#installation)
3. [Premier programme](#premier-programme)
4. [Afficher du texte](#afficher-du-texte)
5. [Variables](#variables)
6. [Types de données](#types-de-données)
7. [Nombres et calculs](#nombres-et-calculs)
8. [Affectations composées](#affectations-composées)
9. [Booléens](#booléens)
10. [Comparaisons](#comparaisons)
11. [Opérateurs logiques](#opérateurs-logiques)
12. [Opérateurs d'appartenance](#opérateurs-dappartenance)
13. [Opérateurs d'identité](#opérateurs-didentité)
14. [Conditions](#conditions)
15. [Boucles `tantque`](#boucles-tantque)
16. [Boucles `pour`](#boucles-pour)
17. [`interrompre` et `continuer`](#interrompre-et-continuer)
18. [Listes](#listes)
19. [Dictionnaires](#dictionnaires)
20. [Indexation](#indexation)
21. [Tranches](#tranches)
22. [Méthodes de listes](#méthodes-de-listes)
23. [Chaînes de caractères](#chaînes-de-caractères)
24. [Méthodes de chaînes](#méthodes-de-chaînes)
25. [Fonctions](#fonctions)
26. [Paramètres](#paramètres)
27. [Portées locales](#portées-locales)
28. [`retourner`](#retourner)
29. [`nul`](#nul)
30. [Commentaires](#commentaires)
31. [Gestion des erreurs](#gestion-des-erreurs)
32. [Messages d'erreur](#messages-derreur)
33. [Combiner plusieurs fonctionnalités](#combiner-plusieurs-fonctionnalités)
34. [Architecture de PyQ](#architecture-de-pyq)
35. [Référence rapide](#référence-rapide)
36. [Version actuelle](#version-actuelle)

---

# Qu'est-ce que PyQ ?

PyQ est un langage de programmation indépendant écrit pour permettre de programmer avec une syntaxe francophone.

L'idée générale est simple :

**Python possède une syntaxe principalement en anglais. PyQ reprend plusieurs concepts familiers de la programmation de style Python, mais les exprime en français.**

Par exemple :

Python :

    if age >= 18:
        print("Majeur")

PyQ :

    si age >= 18:
        afficher("Majeur")

PyQ n'est pas un traducteur qui transforme automatiquement un programme Python en programme PyQ.

PyQ possède son propre lexer, son propre parser, sa propre représentation AST et son propre interpréteur.

Python sert actuellement à implémenter l'interpréteur de PyQ.

---

# Installation

## Windows

L'installateur Windows fournit un exécutable autonome. Pour lancer PyQ depuis les sources ou installer le paquet Python, Python 3.10 ou plus récent est nécessaire.

### Installer Python

Télécharge Python depuis le site officiel :

https://www.python.org/downloads/

Pendant l'installation, active l'option permettant d'ajouter Python au PATH.

### Vérifier Python

Ouvre l'invite de commandes Windows et exécute :

    python --version

Une version de Python doit être affichée.

### Télécharger PyQ

Avec Git installé :

    git clone https://github.com/Nolabjfjdj/PyQ.git

Puis :

    cd PyQ

### Exécuter PyQ

Lance un exemple :

    python pyq.py exemples/bonjour.pyq

---

# Premier programme

Le programme PyQ le plus simple consiste à afficher du texte.

    afficher("Bonjour le monde !")

Enregistre ce programme dans un fichier portant l'extension `.pyq`.

Par exemple :

    bonjour.pyq

Puis exécute-le avec l'installateur Windows :

    pyq bonjour.pyq

Depuis les sources, utilise `python pyq.py bonjour.pyq`.

Le résultat sera :

    Bonjour le monde !

---

# Afficher du texte

PyQ utilise `afficher()` pour afficher une valeur.

    afficher("Bonjour")
    afficher("Bienvenue sur PyQ")

Une variable peut également être affichée :

    nom = "Nolan"
    afficher(nom)

Une expression peut également être utilisée :

    afficher(10 + 5)

Résultat :

    15

---

# Variables

Une variable permet de stocker une valeur.

    nom = "Nolan"
    age = 14

Une variable peut ensuite être utilisée :

    afficher(nom)
    afficher(age)

Une variable peut également être modifiée :

    age = 14
    age = 15

    afficher(age)

Résultat :

    15

Il n'est pas nécessaire d'écrire un mot-clé particulier pour créer une variable.

---

# Types de données

PyQ prend actuellement en charge plusieurs types de valeurs.

## Chaînes

Une chaîne contient du texte.

    nom = "Nolan"

## Entiers

Un entier est un nombre sans partie décimale.

    age = 14

## Nombres décimaux

PyQ prend également en charge les nombres décimaux.

    prix = 12.5

## Booléens

PyQ possède deux valeurs booléennes :

    vrai
    faux

## `nul`

`nul` représente une absence de valeur.

    valeur = nul

Les types pris en charge sont ceux décrits dans cette référence : chaînes, entiers, nombres décimaux, booléens, `nul`, listes, tuples, dictionnaires et ensembles.

---

# Nombres et calculs

PyQ permet d'effectuer des opérations mathématiques.

## Addition

    afficher(10 + 5)

Résultat :

    15

## Soustraction

    afficher(10 - 5)

Résultat :

    5

## Multiplication

    afficher(10 * 5)

Résultat :

    50

## Division

    afficher(10 / 5)

Résultat :

    2

## Modulo

Le modulo `%` permet d'obtenir le reste d'une division.

    afficher(10 % 3)

Résultat :

    1

## Division entière

L'opérateur `//` permet d'effectuer une division entière.

    afficher(10 // 3)

Résultat :

    3

## Puissance

L'opérateur `**` permet d'effectuer une puissance.

    afficher(2 ** 3)

Résultat :

    8

---

# Priorité des opérations

PyQ respecte la priorité des opérations.

    afficher(10 + 5 * 2)

Résultat :

    20

La multiplication est effectuée avant l'addition.

Les parenthèses permettent de modifier cette priorité :

    afficher((10 + 5) * 2)

Résultat :

    30

---

# Affectations composées

PyQ permet de modifier une variable avec des opérateurs composés.

    nombre = 10

    nombre += 5
    nombre -= 2
    nombre *= 3
    nombre /= 2
    nombre %= 4
    nombre //= 2
    nombre **= 2

Les opérateurs disponibles sont :

    +=
    -=
    *=
    /=
    %=
    //=
    **=

Par exemple :

    score = 10
    score += 5

    afficher(score)

Résultat :

    15

---

# Booléens

Les booléens représentent une valeur vraie ou fausse.

PyQ utilise :

    vrai
    faux

Exemple :

    connecte = vrai

    afficher(connecte)

Ou :

    connecte = faux

    afficher(connecte)

Les booléens sont particulièrement utiles avec les conditions.

---

# Comparaisons

Les comparaisons permettent de vérifier une relation entre deux valeurs.

PyQ prend en charge :

    ==
    !=
    >
    <
    >=
    <=

Exemple :

    age = 14

    afficher(age == 14)
    afficher(age != 10)
    afficher(age > 10)
    afficher(age < 20)
    afficher(age >= 14)
    afficher(age <= 14)

Les résultats d'une comparaison sont des valeurs booléennes.

---

# Opérateurs logiques

PyQ utilise les opérateurs français :

    et
    ou
    non

## `et`

`et` permet de vérifier que plusieurs conditions sont vraies.

    age = 14

    afficher(age >= 13 et age <= 18)

## `ou`

`ou` permet d'accepter plusieurs possibilités.

    age = 14

    afficher(age < 10 ou age == 14)

## `non`

`non` inverse une valeur booléenne.

    connecte = faux

    afficher(non connecte)

---

# Opérateurs d'appartenance

PyQ possède les opérateurs :

    dans
    pas dans

Ils permettent de vérifier si une valeur est présente dans une collection ou une chaîne.

Exemple avec une liste :

    nombres = [10, 20, 30]

    afficher(20 dans nombres)
    afficher(50 pas dans nombres)

Exemple avec une chaîne :

    texte = "Bonjour"

    afficher("jour" dans texte)

---

# Opérateurs d'identité

PyQ possède les opérateurs :

    est
    n'est pas

Ils peuvent notamment être utilisés avec `nul`.

    valeur = nul

    afficher(valeur est nul)
    afficher(valeur n'est pas nul)

---

# Conditions

Les conditions permettent au programme de prendre des décisions.

PyQ utilise `si`.

Exemple :

    age = 18

    si age >= 18:
        afficher("Majeur")

Le bloc appartenant à la condition est défini grâce à l'indentation.

---

# `sinon`

`sinon` permet d'exécuter un autre bloc lorsque la condition précédente est fausse.

    age = 10

    si age >= 18:
        afficher("Majeur")
    sinon:
        afficher("Mineur")

---

# `sinon si`

Plusieurs conditions peuvent être enchaînées avec `sinon si`.

    age = 14

    si age >= 18:
        afficher("Majeur")
    sinon si age >= 13:
        afficher("Adolescent")
    sinon:
        afficher("Enfant")

PyQ teste les conditions dans l'ordre.

---

# Indentation

L'indentation est importante dans PyQ.

Elle permet de déterminer quelles instructions appartiennent à un bloc.

    age = 18

    si age >= 18:
        afficher("Majeur")

L'instruction `afficher()` appartient au bloc de la condition grâce à son indentation.

Cette organisation est utilisée pour les conditions, les boucles, les fonctions et les structures similaires.

---

# Boucles `tantque`

Une boucle `tantque` répète un bloc tant qu'une condition est vraie.

    compteur = 1

    tantque compteur <= 5:
        afficher(compteur)
        compteur = compteur + 1

Résultat :

    1
    2
    3
    4
    5

Il faut faire attention à ce que la condition puisse finalement devenir fausse.

---

# Boucles `pour`

Une boucle `pour` permet de parcourir les éléments d'une collection.

    nombres = [10, 20, 30]

    pour nombre dans nombres:
        afficher(nombre)

Résultat :

    10
    20
    30

---

# `interrompre` et `continuer`

## `interrompre`

`interrompre` permet de quitter immédiatement une boucle.

    compteur = 0

    tantque compteur < 10:
        compteur += 1

        si compteur == 5:
            interrompre

        afficher(compteur)

La boucle s'arrête lorsque `compteur` atteint 5.

## `continuer`

`continuer` permet de passer directement à l'itération suivante.

    compteur = 0

    tantque compteur < 5:
        compteur += 1

        si compteur == 3:
            continuer

        afficher(compteur)

---

# Listes

Une liste permet de stocker plusieurs valeurs.

    nombres = [10, 20, 30, 40]

On peut accéder à un élément avec son index.

    afficher(nombres[0])

Résultat :

    10

Les index commencent à zéro.

Ainsi :

    nombres[0]

correspond au premier élément.

    nombres[1]

correspond au deuxième élément.

---

# Modifier une liste

Les éléments d'une liste peuvent être modifiés.

    nombres = [10, 20, 30]

    nombres[1] = 50

    afficher(nombres[1])

Résultat :

    50

---

# Listes imbriquées

Une liste peut contenir d'autres listes.

    matrice = [[1, 2], [3, 4]]

On peut accéder à plusieurs niveaux :

    afficher(matrice[0][1])

Résultat :

    2

---

# Dictionnaires

Un dictionnaire permet d'associer des clés à des valeurs.

    utilisateur = {
        "nom": "Nolan",
        "age": 14
    }

On peut accéder à une valeur grâce à sa clé :

    afficher(utilisateur["nom"])
    afficher(utilisateur["age"])

---

# Modifier un dictionnaire

Une valeur peut être modifiée :

    utilisateur = {
        "nom": "Nolan",
        "age": 14
    }

    utilisateur["age"] = 15

    afficher(utilisateur["age"])

---

# Dictionnaires imbriqués

Les dictionnaires peuvent contenir d'autres dictionnaires.

    utilisateur = {
        "nom": "Nolan",
        "profil": {
            "niveau": 3
        }
    }

L'accès aux valeurs imbriquées peut être réalisé avec plusieurs indexations.

---

# Indexation

L'indexation permet d'accéder à un élément précis d'une liste ou d'une chaîne.

Avec une liste :

    nombres = [10, 20, 30]

    afficher(nombres[0])
    afficher(nombres[1])
    afficher(nombres[2])

Avec une chaîne :

    texte = "Bonjour"

    afficher(texte[0])

Les indices négatifs sont également pris en charge.

---

# Tranches

Les tranches permettent d'extraire une partie d'une liste ou d'une chaîne.

Exemple :

    nombres = [10, 20, 30, 40, 50]

    afficher(nombres[1:4])

Autres formes :

    afficher(nombres[:3])
    afficher(nombres[2:])
    afficher(nombres[::-1])

Les tranches permettent notamment de sélectionner une partie d'une collection ou de l'inverser.

---

# Méthodes de listes

PyQ fournit des méthodes permettant de manipuler les listes.

Exemple :

    nombres = [10, 20, 30]

    afficher(nombres.taille())

Pour ajouter une valeur :

    nombres.ajouter(40)

Pour retirer une valeur :

    nombres.retirer(20)

Ces méthodes permettent de modifier ou d'interroger les listes sans devoir gérer manuellement toutes les opérations.

---

# Chaînes de caractères

Les chaînes de caractères permettent de stocker du texte.

    message = "Bonjour le monde"

    afficher(message)

Une chaîne peut être utilisée dans une expression ou stockée dans une variable.

---

# Méthodes de chaînes

PyQ fournit plusieurs méthodes pour manipuler les chaînes.

Exemple :

    texte = "Bonjour le monde"

    afficher(texte.taille())
    afficher(texte.majuscule())
    afficher(texte.minuscule())
    afficher(texte.titre())
    afficher(texte.inverser())

Les méthodes disponibles incluent notamment :

    taille()
    contient()
    commence_par()
    finit_par()
    majuscule()
    minuscule()
    titre()
    inverser()
    repetitions()
    remplacer()
    separer()
    joindre()

Ces méthodes permettent d'effectuer différentes opérations sur du texte.

---

# Fonctions

Une fonction permet de regrouper des instructions afin de pouvoir les réutiliser.

PyQ utilise le mot-clé `fonction`.

    fonction saluer():
        afficher("Bonjour")

Une fonction peut ensuite être appelée :

    saluer()

---

# Paramètres

Une fonction peut recevoir des paramètres.

    fonction saluer(nom):
        afficher("Bonjour")
        afficher(nom)

Appel :

    saluer("Nolan")

Une fonction peut avoir plusieurs paramètres :

    fonction additionner(a, b):
        afficher(a + b)

    additionner(10, 5)

---

# Portées locales

Les fonctions possèdent leur propre portée locale.

Une variable créée à l'intérieur d'une fonction peut donc appartenir à cette fonction plutôt qu'au programme global.

Exemple :

    fonction test():
        message = "Bonjour"
        afficher(message)

    test()

La portée locale permet d'éviter que toutes les variables utilisées dans une fonction deviennent automatiquement des variables globales.

---

# `retourner`

Une fonction peut renvoyer une valeur avec `retourner`.

    fonction additionner(a, b):
        retourner a + b

La valeur retournée peut être stockée :

    resultat = additionner(10, 5)

    afficher(resultat)

Résultat :

    15

Une fonction peut également être appelée directement dans une expression.

---

# Fonctions dans les expressions

Une fonction qui retourne une valeur peut être utilisée dans une expression.

    fonction doubler(nombre):
        retourner nombre * 2

    resultat = doubler(5) + 10

    afficher(resultat)

Résultat :

    20

---

# `nul`

`nul` représente une absence de valeur.

    valeur = nul

    afficher(valeur)

Il peut également être utilisé dans une comparaison :

    valeur = nul

    afficher(valeur est nul)

---

# Commentaires

Les commentaires commencent avec `#`.

Exemple :

    # Ceci est un commentaire
    afficher("Bonjour")

Un commentaire permet d'écrire une information destinée aux personnes qui lisent le code.

Le commentaire n'est pas exécuté comme une instruction.

---

# Gestion des erreurs

PyQ permet de gérer certaines erreurs d'exécution avec :

    essayer
    sauf
    enfin

Exemple :

    essayer:
        nombre = 10 / 0
        afficher(nombre)
    sauf:
        afficher("Une erreur est survenue")
    enfin:
        afficher("Fin du traitement")

Si une erreur survient dans le bloc `essayer`, le bloc `sauf` peut être exécuté.

Le bloc `enfin` est exécuté à la fin du traitement.

---

# Messages d'erreur

PyQ fournit des messages d'erreur d'exécution qui peuvent notamment indiquer le numéro de ligne concerné.

Cela permet de trouver plus facilement l'endroit où le programme rencontre un problème.

Lorsqu'une erreur apparaît, il est recommandé de regarder :

1. le numéro de ligne indiqué ;
2. l'instruction présente sur cette ligne ;
3. les valeurs utilisées ;
4. la structure du bloc concerné ;
5. les lignes précédentes qui peuvent avoir modifié une variable.

---

# Combiner plusieurs fonctionnalités

Les fonctionnalités de PyQ peuvent être combinées.

Par exemple, une liste peut être parcourue avec une boucle et une condition peut être utilisée à l'intérieur.

    nombres = [1, 2, 3, 4, 5]

    pour nombre dans nombres:
        si nombre % 2 == 0:
            afficher(nombre)

Résultat :

    2
    4

Les fonctions peuvent également utiliser des listes, des conditions et des boucles.

    fonction afficher_pairs(nombres):
        pour nombre dans nombres:
            si nombre % 2 == 0:
                afficher(nombre)

    valeurs = [1, 2, 3, 4, 5, 6]

    afficher_pairs(valeurs)

---

# Créer un petit programme

Un programme PyQ peut combiner plusieurs fonctionnalités.

Exemple :

    fonction verifier_age(age):
        si age >= 18:
            retourner "Majeur"
        sinon si age >= 13:
            retourner "Adolescent"
        sinon:
            retourner "Enfant"

    ages = [8, 14, 20]

    pour age dans ages:
        resultat = verifier_age(age)
        afficher(resultat)

Ce programme utilise :

- une fonction ;
- un paramètre ;
- `retourner` ;
- plusieurs conditions ;
- une liste ;
- une boucle `pour` ;
- des variables ;
- `afficher()`.

---

# Architecture de PyQ

PyQ suit une architecture classique pour un langage interprété.

Le chemin général est :

    Fichier .pyq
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

---

# Lexer

Le lexer analyse le texte du programme.

Il transforme le code source en une suite de tokens.

Un token représente une unité reconnue du langage.

Le lexer de PyQ prend notamment en compte :

- les nombres ;
- les chaînes ;
- les identifiants ;
- les opérateurs ;
- les parenthèses ;
- les crochets ;
- les accolades ;
- les virgules ;
- les points ;
- les deux-points ;
- les nouvelles lignes ;
- l'indentation ;
- la désindentation ;
- les commentaires.

---

# Parser

Le parser reçoit les tokens produits par le lexer.

Il construit ensuite une représentation structurée du programme.

Le parser prend notamment en charge les constructions correspondant aux fonctionnalités du langage :

- affectations ;
- affectations composées ;
- expressions ;
- appels de fonctions ;
- comparaisons ;
- opérations logiques ;
- opérateurs d'appartenance ;
- opérateurs d'identité ;
- listes ;
- dictionnaires ;
- indexation ;
- tranches ;
- méthodes ;
- conditions ;
- boucles ;
- fonctions ;
- valeurs de retour ;
- gestion des erreurs.

---

# AST

AST signifie **Abstract Syntax Tree**, ou arbre syntaxique abstrait.

L'AST représente la structure logique du programme.

Au lieu de manipuler directement le texte original, l'interpréteur peut travailler avec cette structure.

Cela permet notamment de distinguer les différentes parties d'un programme :

- expressions ;
- valeurs ;
- variables ;
- affectations ;
- conditions ;
- boucles ;
- fonctions ;
- appels ;
- retours ;
- gestion des erreurs.

---

# Interpréteur

L'interpréteur exécute directement l'AST de PyQ.

Le programme `.pyq` n'est donc pas converti en programme Python avant son exécution.

Python sert actuellement d'environnement d'implémentation de l'interpréteur.

Cette distinction est importante :

**PyQ est le langage.**

**Python est actuellement utilisé pour construire son interpréteur.**

---

# Python et PyQ

PyQ s'inspire de nombreux concepts familiers de Python, mais PyQ n'est pas Python traduit mot à mot.

Quelques correspondances courantes :

| Python | PyQ |
|---|---|
| `print()` | `afficher()` |
| `if` | `si` |
| `elif` | `sinon si` |
| `else` | `sinon` |
| `while` | `tantque` |
| `for` | `pour` |
| `in` | `dans` |
| `not` | `non` |
| `and` | `et` |
| `or` | `ou` |
| `True` | `vrai` |
| `False` | `faux` |
| `None` | `nul` |
| `return` | `retourner` |
| `def` | `fonction` |
| `break` | `interrompre` |
| `continue` | `continuer` |
| `try` | `essayer` |
| `except` | `sauf` |
| `finally` | `enfin` |

Cette table sert à comprendre l'idée générale de PyQ.

PyQ possède néanmoins son propre fonctionnement interne.

---

# Référence rapide

## Affichage

    afficher(valeur)

## Variable

    nom = valeur

## Condition

    si condition:
        instructions

## Sinon

    sinon:
        instructions

## Sinon si

    sinon si condition:
        instructions

## Boucle

    tantque condition:
        instructions

## Parcours

    pour element dans collection:
        instructions

## Fonction

    fonction nom(parametre):
        instructions

## Retour

    retourner valeur

## Liste

    valeurs = [1, 2, 3]

## Dictionnaire

    donnees = {
        "nom": "Nolan"
    }

## Commentaire

    # commentaire

## Gestion des erreurs

    essayer:
        instructions
    sauf:
        instructions
    enfin:
        instructions

---

# Conseils pour apprendre PyQ

Si tu débutes complètement en programmation, il est recommandé de suivre cet ordre :

1. Afficher du texte
2. Variables
3. Types de données
4. Calculs
5. Comparaisons
6. Booléens
7. Conditions
8. Boucles
9. Listes
10. Dictionnaires
11. Chaînes de caractères
12. Fonctions
13. Valeurs de retour
14. Gestion des erreurs

Ne cherche pas forcément à tout apprendre immédiatement.

Commence par écrire de petits programmes.

Par exemple :

    nom = "Nolan"
    age = 14

    si age >= 13:
        afficher("Bonjour")
        afficher(nom)

Puis ajoute progressivement des fonctionnalités.

---

# Exemples disponibles

Le dépôt PyQ contient plusieurs exemples permettant d'expérimenter différentes fonctionnalités.

Ils se trouvent dans le dossier :

    exemples/

On y trouve notamment des exemples concernant :

- les variables ;
- les calculs ;
- les comparaisons ;
- les booléens ;
- les conditions ;
- les boucles ;
- les listes ;
- les dictionnaires ;
- les fonctions ;
- les commentaires ;
- les nombres décimaux ;
- `nul` ;
- les opérateurs ;
- les tranches ;
- les méthodes de chaînes ;
- la gestion des erreurs.

Pour tester un exemple :

    python pyq.py exemples/nom_du_fichier.pyq

---

# Tuples et compréhensions

Les tuples sont créés avec des parenthèses. Ils peuvent être indexés et découpés comme les listes. Un tuple contenant un seul élément exige une virgule :

    coordonnees = (10, 20)
    seul = (42,)
    afficher(coordonnees[0])

Les compréhensions de listes acceptent une boucle `pour` et un filtre `si` facultatif :

    nombres = [1, 2, 3, 4]
    doubles = [nombre * 2 pour nombre dans nombres]
    pairs = [nombre pour nombre dans nombres si nombre % 2 == 0]

Les compréhensions de dictionnaires utilisent une paire clé-valeur :

    carres = {nombre: nombre ** 2 pour nombre dans nombres}

# Modules PyQ

`importer` charge et exécute un fichier `.pyq`. Les variables et fonctions définies dans ce fichier sont disponibles après l'import. Un fichier importé une fois par un interpréteur n'est pas exécuté de nouveau lors d'un import répété.

    importer "outils.pyq"
    afficher(saluer("PyQ"))

Les chemins relatifs sont résolus depuis le dossier du fichier PyQ qui effectue l'import. Les modules Python ne sont pas importables avec cette syntaxe.

# Limites actuelles

PyQ 1.0.0 définit les fonctionnalités et la syntaxe prises en charge par cette version. PyQ n'est pas compatible avec l'ensemble de Python : les programmes utilisent la grammaire PyQ et les fonctions natives décrites dans cette documentation. `importer` charge des fichiers `.pyq`; les modules Python externes ne sont pas importables depuis PyQ. Python 3.10 ou plus récent est requis uniquement pour exécuter PyQ depuis ses sources ou son paquet Python; l'exécutable Windows est autonome.

---

# Conversions et types

PyQ propose des fonctions natives pour convertir les valeurs :

    entier("42")
    decimal("12.5")
    texte(2026)
    booleen(1)

La fonction `type_de()` renvoie le nom du type :

    afficher(type_de(42))
    afficher(type_de("bonjour"))

Les fonctions de vérification disponibles sont :

    est_nombre()
    est_texte()
    est_liste()
    est_tuple()
    est_dictionnaire()
    est_booleen()
    est_nul()

Chaque fonction de vérification reçoit une seule valeur et renvoie un booléen.

# Ensembles

La fonction `ensemble()` crée un ensemble à partir d'une valeur parcourable :

    nombres = ensemble([1, 2, 2, 3])

Les doublons sont automatiquement supprimés.

Les méthodes disponibles comprennent :

    nombres.ajouter(4)
    nombres.retirer(1)
    nombres.contient(2)
    nombres.taille()

Les opérations entre ensembles comprennent :

    premier.union(second)
    premier.intersection(second)
    premier.difference(second)

# Méthodes avancées des collections

Les listes disposent notamment des méthodes suivantes :

    liste.vider()
    liste.copier()
    liste.inverser()
    liste.trier()
    liste.compter(valeur)
    liste.position(valeur)
    liste.inserer(index, valeur)
    liste.ajouter_tout(collection)
    liste.retirer_dernier()

Les tuples proposent également des méthodes de consultation :

    tuple.taille()
    tuple.contient(valeur)
    tuple.compter(valeur)
    tuple.position(valeur)
    tuple.inverser()

Les dictionnaires disposent notamment de :

    dictionnaire.cles()
    dictionnaire.valeurs()
    dictionnaire.elements()
    dictionnaire.obtenir(cle)
    dictionnaire.contient(cle)
    dictionnaire.supprimer(cle)
    dictionnaire.fusionner(autre)
    dictionnaire.vider()
    dictionnaire.copier()

Ces méthodes complètent les opérations d'indexation et de modification déjà disponibles.

# Version actuelle

**PyQ 1.0.0**

PyQ 1.0.0 stabilise le lexer, le parser, l'AST, l'interpréteur, la commande `pyq` et les distributions Python. La référence ci-dessus décrit les fonctionnalités prises en charge dans cette version.

PyQ n'est pas une implémentation complète de Python. La syntaxe française, les types, les fonctions natives et les modules `.pyq` sont définis par PyQ. Les modules Python et leur bibliothèque standard ne sont pas directement accessibles depuis les programmes PyQ. L'exécutable Windows peut être utilisé sans installation séparée de Python; depuis les sources ou un paquet Python, Python 3.10 ou plus récent est nécessaire.

---

# À propos du projet

PyQ est un projet indépendant créé par **LaBanane415**.

Le développement est réalisé sous l'identité GitHub **Nolabjfjdj**.

L'objectif du projet est de construire progressivement un langage de programmation francophone possédant sa propre syntaxe et son propre interpréteur.

PyQ est un projet en développement et sa syntaxe peut continuer à évoluer.

---

# Licence

PyQ est distribué sous licence MIT.

La licence complète se trouve dans le fichier :

    LICENSE

---

# Documentation

Cette documentation a pour objectif d'expliquer PyQ de manière simple tout en servant de référence pour la syntaxe et les fonctionnalités actuellement disponibles.

Lorsque le langage évolue, cette documentation peut être mise à jour afin de correspondre aux nouvelles versions de PyQ.

---

# Fonctions mathématiques avancées

PyQ propose plusieurs fonctions mathématiques natives.

## Trigonométrie

Les fonctions trigonométriques utilisent des angles exprimés en radians.

    sinus(0)
    cosinus(0)
    tangente(0)

## Conversion des angles

    radians(180)
    degres(3.141592653589793)

## Logarithme

`logarithme()` calcule le logarithme naturel avec un seul argument ou le logarithme dans une base donnée avec deux arguments.

    afficher(logarithme(10))
    afficher(logarithme(100, 10))

La valeur doit être strictement positive. Une base doit également être positive et différente de 1.

## Exponentielle

    afficher(exponentielle(1))

Cette fonction calcule (e^x).



---

# Constructeurs et fonctions de collections

PyQ fournit des fonctions natives pour créer et parcourir des collections.

## Constructeurs

    liste()
    liste((1, 2, 3))

    tuple([1, 2, 3])
    dictionnaire([("nom", "PyQ")])

Sans argument, `liste()`, `tuple()` et `dictionnaire()` créent respectivement une collection vide.

## Numéroter les éléments

`enumerer()` renvoie une liste de paires contenant l'index et la valeur.

    afficher(enumerer(["rouge", "vert", "bleu"]))

## Trier

`trier()` renvoie une nouvelle liste triée. Le deuxième argument facultatif active l'ordre décroissant.

    afficher(trier([3, 1, 2]))
    afficher(trier([3, 1, 2], vrai))

## Inverser

`inverser()` renvoie une nouvelle liste contenant les éléments dans l'ordre inverse.

    afficher(inverser([1, 2, 3]))

Ces fonctions ne modifient pas la collection d'origine.


## Tester une collection

`tous()` renvoie vrai si tous les éléments sont considérés comme vrais. Une collection vide renvoie vrai.

`au_moins_un()` renvoie vrai dès qu'un élément est considéré comme vrai. Une collection vide renvoie faux.

    afficher(tous([vrai, 1, "ok"]))
    afficher(au_moins_un([faux, 0, 2]))


---

# Fonctions d'ordre supérieur

Les fonctions PyQ peuvent être transmises comme arguments à d'autres fonctions.

## Transformer une collection

`transformer(fonction, collection)` appelle la fonction sur chaque élément et renvoie une nouvelle liste des résultats.

    fonction doubler(nombre):
        retourner nombre * 2

    afficher(transformer(doubler, [1, 2, 3]))

## Filtrer une collection

`filtrer(fonction, collection)` conserve les éléments pour lesquels la fonction renvoie une valeur vraie.

    fonction est_pair(nombre):
        retourner nombre % 2 == 0

    afficher(filtrer(est_pair, [1, 2, 3, 4]))

## Réduire une collection

`reduire(fonction, collection)` combine les éléments successivement. La fonction reçoit l'accumulateur puis l'élément suivant. La collection doit contenir au moins un élément.

    fonction additionner(a, b):
        retourner a + b

    afficher(reduire(additionner, [1, 2, 3, 4]))

## Appeler une fonction

`appliquer(fonction, valeur)` appelle une fonction PyQ avec une valeur.

    afficher(appliquer(doubler, 5))


## Fonctions anonymes

Une fonction courte peut être créée directement avec `anonyme`. Les paramètres sont placés entre parenthèses, puis l'expression de retour suit les deux-points.

    doubler = anonyme(nombre): nombre * 2
    afficher(doubler(5))

Les fonctions anonymes peuvent être passées à `transformer()`, `filtrer()`, `reduire()` et `appliquer()`.

    afficher(transformer(anonyme(x): x * 2, [1, 2, 3]))
    afficher(filtrer(anonyme(x): x > 1, [1, 2, 3]))


# Classes et programmation orientée objet

PyQ permet de définir des classes avec le mot-clé `classe`, de créer des instances, d'ajouter des attributs et de définir des méthodes.

```
classe Personne:
    fonction initialiser(self, nom):
        self.nom = nom
    fonction saluer(self):
        retourner "Bonjour " + self.nom

personne = Personne("Nolan")
afficher(personne.saluer())
```

Le paramètre `self` représente l'instance utilisée pour appeler la méthode. La méthode `initialiser` est appelée automatiquement lors de la création d'une instance. Le nom `__init__` est également reconnu.

## Héritage

Une classe peut hériter d'une autre classe en indiquant son nom entre parenthèses.

```
classe Animal:
    fonction parler(self):
        retourner "Un son"

classe Chien(Animal):
    fonction aboyer(self):
        retourner "Wouf"

chien = Chien()
afficher(chien.parler())
afficher(chien.aboyer())
```

Une classe dérivée récupère les méthodes et attributs de sa classe parente. Une méthode définie dans la classe dérivée remplace la méthode héritée portant le même nom.

Les attributs d'instance peuvent être créés et modifiés avec `self.nom` dans une méthode ou avec `objet.nom` depuis le programme.

Les fonctions `type_de()`, `est_classe()` et `est_instance()` permettent également d'identifier ces valeurs. `est_de(objet, classe)` vérifie si une instance appartient à une classe ou à l'une de ses classes parentes. `sous_classe(classe, parent)` vérifie une relation d'héritage.

Les attributs de classe peuvent être lus et modifiés avec `NomDeClasse.attribut`.

Une méthode redéfinie peut appeler l'implémentation héritée avec `super().nom_de_methode()`. Cette fonction est réservée aux méthodes d'instance d'une classe qui possède une classe parente.

## Propriétés calculées

Une propriété calculée utilise le mot-clé `propriete` devant une fonction. Lorsqu'elle est lue depuis une instance, la fonction est exécutée automatiquement sans parenthèses.

```
classe Rectangle:
    fonction initialiser(self, largeur, hauteur):
        self.largeur = largeur
        self.hauteur = hauteur
    propriete fonction aire(self):
        retourner self.largeur * self.hauteur

rectangle = Rectangle(4, 5)
afficher(rectangle.aire)
```

Une propriété peut également être modifiée en définissant un accesseur avec `definir propriete nom(self, valeur)`. L'accesseur reçoit l'instance et la nouvelle valeur. Il peut valider cette valeur ou lever une erreur avant de modifier les attributs internes.

## Méthodes statiques

Une méthode statique ne reçoit pas automatiquement `self`. Elle peut être appelée depuis la classe ou une instance.

```
classe Calcul:
    statique fonction doubler(nombre):
        retourner nombre * 2

afficher(Calcul.doubler(5))
```

La prise en charge actuelle couvre les classes, les instances, les méthodes d'instance, les méthodes statiques, les méthodes de classe, les propriétés calculées, les attributs de classe, les constructeurs, `super()` et l'héritage simple. L'héritage multiple et les métaclasses ne sont pas pris en charge.


# Itérateurs

La fonction `iterer(collection)` crée un itérateur à partir d'une collection parcourable. `suivant(iterateur)` renvoie l'élément suivant. Une valeur par défaut facultative peut être fournie pour éviter l'erreur lorsque l'itérateur est épuisé.

```
curseur = iterer([10, 20, 30])
afficher(suivant(curseur))
afficher(suivant(curseur))
afficher(suivant(curseur, nul))
```

`est_iterateur(valeur)` vérifie si une valeur est un itérateur PyQ. `est_parcourable(valeur)` vérifie si une valeur peut être utilisée dans une boucle `pour`. Les listes, tuples, chaînes, dictionnaires et ensembles peuvent être parcourus.


## Méthodes de classe

Une méthode de classe utilise le mot-clé `classe` devant `fonction`. Elle reçoit automatiquement la classe appelée comme premier argument, généralement nommé `cls`.

```
classe Personne:
    fonction initialiser(self, nom):
        self.nom = nom
    classe fonction creer(cls, nom):
        retourner cls(nom)

personne = Personne.creer("Nolan")
afficher(personne.nom)
```

Une méthode de classe peut être appelée depuis la classe ou depuis une instance. Lorsqu'elle est héritée, elle reçoit la classe réellement utilisée pour l'appel, ce qui permet notamment de créer des instances de la classe dérivée.


## Exemple de propriété modifiable

```
classe Rectangle:
    fonction initialiser(self, largeur):
        self._largeur = largeur

    propriete fonction largeur(self):
        retourner self._largeur

    definir propriete largeur(self, valeur):
        si valeur <= 0:
            lever "La largeur doit être positive"
        self._largeur = valeur

rectangle = Rectangle(4)
rectangle.largeur = 8
afficher(rectangle.largeur)
```

Si une propriété ne possède pas d'accesseur d'écriture, son affectation est refusée.


# Assertions et fonctions numériques complémentaires

## Vérifier une condition

`affirmer(condition)` interrompt l'exécution avec une erreur si la condition est fausse. Un deuxième argument permet de personnaliser le message.

    affirmer(2 + 2 == 4)
    affirmer(age >= 0, "L'âge ne peut pas être négatif")

## Parité d'un entier

`est_pair()` et `est_impair()` vérifient si un entier est pair ou impair.

    afficher(est_pair(8))
    afficher(est_impair(7))

Ces fonctions attendent un entier et refusent les nombres décimaux et les booléens.

## Quotient et reste

`quotient_reste(dividende, diviseur)` renvoie un tuple contenant le quotient de la division entière puis son reste.

    afficher(quotient_reste(17, 5))

Le diviseur ne peut pas être zéro.

## Statistiques simples

Les fonctions suivantes acceptent une collection parcourable non vide contenant uniquement des nombres :

- `moyenne(collection)` calcule la moyenne arithmétique ;
- `mediane(collection)` renvoie la valeur centrale après tri, ou la moyenne des deux valeurs centrales ;
- `etendue(collection)` calcule la différence entre la plus grande et la plus petite valeur.

    valeurs = [12, 4, 8, 6, 10]
    afficher(moyenne(valeurs))
    afficher(mediane(valeurs))
    afficher(etendue(valeurs))

Une collection vide ou contenant une valeur qui n'est pas numérique provoque une erreur d'exécution.


# Fonctions de théorie des nombres

PyQ propose plusieurs fonctions pour effectuer des calculs sur les entiers.

- `pgcd(a, b)` renvoie le plus grand commun diviseur de deux entiers.
- `ppcm(a, b)` renvoie le plus petit commun multiple.
- `puissance_modulaire(base, exposant, modulo)` calcule une puissance avec réduction modulo.
- `est_premier(n)` indique si un entier est premier.
- `diviseurs(n)` renvoie la liste triée des diviseurs positifs d'un entier strictement positif.
- `nombres_premiers(limite)` renvoie les nombres premiers inférieurs ou égaux à la limite.

    afficher(pgcd(48, 18))
    afficher(ppcm(12, 18))
    afficher(puissance_modulaire(2, 10, 1000))
    afficher(est_premier(29))
    afficher(diviseurs(36))
    afficher(nombres_premiers(30))

Les fonctions qui attendent des entiers refusent les nombres décimaux et les booléens. `diviseurs(0)` est refusé, car zéro possède une infinité de diviseurs. `nombres_premiers(0)` et `nombres_premiers(1)` renvoient une liste vide.


# Manipulation du JSON

PyQ peut convertir des valeurs en JSON, lire du JSON depuis une chaîne et échanger des données avec des fichiers.

- `json_texte(valeur)` convertit une valeur compatible en texte JSON. Une indentation facultative peut être fournie.
- `lire_json_texte(texte)` analyse une chaîne JSON et renvoie la valeur correspondante.
- `lire_json(chemin)` lit et analyse un fichier JSON UTF-8.
- `écrire_json(chemin, valeur)` écrit une valeur dans un fichier JSON UTF-8. Une indentation facultative peut être fournie en troisième argument.

    donnees = {"nom": "PyQ", "actif": vrai, "version": 1}
    contenu = json_texte(donnees, 4)
    afficher(lire_json_texte(contenu))
    écrire_json("donnees.json", donnees)
    recharge = lire_json("donnees.json")

Les chaînes JSON invalides, les chemins illisibles et les valeurs non compatibles avec JSON produisent une erreur d'exécution. Les fichiers sont résolus par rapport au dossier de base du programme.


# Fonctions aléatoires

PyQ fournit quatre fonctions pour produire des valeurs ou réorganiser une collection de manière aléatoire.

- `aleatoire()` renvoie un nombre décimal supérieur ou égal à 0 et strictement inférieur à 1.
- `aleatoire_entier(minimum, maximum)` renvoie un entier compris entre les deux bornes, bornes incluses.
- `choisir(collection)` renvoie un élément choisi au hasard dans une collection non vide.
- `melanger(collection)` renvoie une nouvelle liste contenant les éléments dans un ordre aléatoire. La collection d'origine n'est pas modifiée.

    afficher(aleatoire())
    afficher(aleatoire_entier(1, 100))
    afficher(choisir(["rouge", "vert", "bleu"]))
    afficher(melanger([1, 2, 3, 4, 5]))

`aleatoire_entier()` attend deux entiers et la borne minimale ne peut pas dépasser la borne maximale. `choisir()` et `melanger()` attendent une valeur parcourable ; choisir dans une collection vide provoque une erreur.


# Gestion des fichiers et dossiers

Les chemins relatifs utilisés par ces fonctions sont résolus depuis le dossier de base du programme.

## Vérifier un chemin

- `chemin_existe(chemin)` indique si le chemin existe.
- `est_fichier(chemin)` vérifie qu'il s'agit d'un fichier.
- `est_dossier(chemin)` vérifie qu'il s'agit d'un dossier.

## Créer et lister des dossiers

`creer_dossier(chemin)` crée un dossier, ainsi que ses parents si nécessaire. Un deuxième argument booléen facultatif permet de désactiver la création des parents.

`lister_fichiers(chemin)` renvoie les noms des éléments contenus dans un dossier. Sans argument, le dossier de base est utilisé.

## Informations sur un chemin

- `nom_fichier(chemin)` renvoie le dernier nom du chemin.
- `extension_fichier(chemin)` renvoie son extension, avec le point.
- `chemin_parent(chemin)` renvoie le dossier parent.

## Supprimer un fichier

`supprimer_fichier(chemin)` supprime un fichier existant. Cette fonction ne supprime pas les dossiers.

    creer_dossier("documents")
    écrire_fichier("documents/note.txt", "Bonjour")
    afficher(lister_fichiers("documents"))
    supprimer_fichier("documents/note.txt")

Les opérations impossibles ou les chemins invalides produisent une erreur d'exécution. Vérifie le chemin avant de supprimer un fichier.


# Utilitaires avancés de collections

PyQ propose plusieurs fonctions pour combiner et organiser des collections.

- `zipper(collection1, collection2, ...)` combine les éléments de plusieurs collections dans une liste de tuples. Le résultat s'arrête à la collection la plus courte.
- `aplatir(collection)` aplatit un niveau de listes et de tuples imbriqués. Les autres valeurs sont conservées.
- `regrouper(collection, taille)` découpe une collection en groupes de la taille indiquée. Le dernier groupe peut être plus petit.
- `premier(collection)` renvoie le premier élément.
- `dernier(collection)` renvoie le dernier élément.

    afficher(zipper([1, 2, 3], ["a", "b"]))
    afficher(aplatir([[1, 2], [3, 4]]))
    afficher(regrouper([1, 2, 3, 4, 5], 2))
    afficher(premier([10, 20, 30]))
    afficher(dernier([10, 20, 30]))

Les collections doivent être parcourables. `premier()` et `dernier()` refusent les collections vides, et la taille de `regrouper()` doit être un entier strictement positif.


# Dates et heures

PyQ propose des fonctions natives pour obtenir la date et l'heure actuelles et manipuler des dates.

## Date et heure actuelles

- `date_actuelle()` renvoie la date au format ISO `AAAA-MM-JJ`.
- `heure_actuelle()` renvoie l'heure au format `HH:MM:SS`.
- `date_heure_actuelle()` renvoie la date et l'heure au format ISO.

## Conversion et formatage

`formater_date(date_iso, format)` convertit une date ISO vers un format personnalisé avec les directives de formatage de date de Python.

`date_depuis_texte(texte, format)` analyse un texte selon un format donné et renvoie une date au format ISO avec l'heure.

    afficher(formater_date("2024-12-25", "%d/%m/%Y"))
    afficher(date_depuis_texte("25/12/2024", "%d/%m/%Y"))

## Calculs

- `ajouter_jours(date_iso, nombre)` ajoute ou retire un nombre entier de jours.
- `difference_jours(date1, date2)` renvoie le nombre de jours entre deux dates. Le résultat est positif si la deuxième date est postérieure à la première.

    afficher(ajouter_jours("2024-02-28", 2))
    afficher(difference_jours("2024-01-01", "2024-01-31"))

Les fonctions de calcul attendent des dates au format ISO `AAAA-MM-JJ`. Les dates impossibles et les formats invalides provoquent une erreur d'exécution.


# Méthodes avancées de chaînes

Les chaînes disposent de méthodes supplémentaires pour nettoyer, découper et formater du texte.

- `rogner()` supprime les espaces au début et à la fin. Un argument facultatif permet de préciser les caractères à retirer.
- `rogner_gauche()` et `rogner_droite()` retirent les caractères au début ou à la fin.
- `remplir(longueur[, caractère])` complète la chaîne à droite jusqu'à la longueur demandée. Le caractère de remplissage vaut un espace par défaut et doit contenir exactement un caractère.
- `partitionner(séparateur)` renvoie un tuple contenant la partie avant le premier séparateur, le séparateur et la partie après.
- `separer()` découpe sur les espaces. Elle accepte aussi un séparateur et un nombre maximal de découpes facultatif.
- `remplacer(ancien, nouveau[, limite])` remplace les occurrences, avec une limite facultative.

Exemple :

```
message = "  Bonjour le monde  "
afficher(message.rogner())
afficher(message.rogner_gauche())
afficher("un,deux,trois".separer(",", 1))
afficher("banane".remplacer("a", "o", 1))
afficher("PyQ".remplir(8, "."))
afficher("nom:valeur".partitionner(":"))
```


## Index de départ pour l'énumération

`enumerer(collection, debut)` permet de choisir le premier index. Sans deuxième argument, l'index commence à zéro.

```
forfait = enumerer(["rouge", "vert"], 1)
afficher(forfait)
```
