import contextlib
import io
import unittest

from pyq.interpreter import Interpreter
from pyq.lexer import Lexer
from pyq.parser import Parser


class PyQRuntimeTests(unittest.TestCase):
    def run_program(self, source):
        output = io.StringIO()
        interpreter = Interpreter()

        with contextlib.redirect_stdout(output):
            tokens = Lexer(source).tokenize()
            program = Parser(tokens).parse()
            interpreter.execute(program)

        return output.getvalue().splitlines()

    def test_try_except_finally(self):
        result = self.run_program(
            "essayer:\n"
            "    valeur = 10 / 0\n"
            "sauf erreur:\n"
            "    afficher(erreur)\n"
            "enfin:\n"
            "    afficher(\"termine\")\n"
        )
        self.assertEqual(result, ["Division par zéro", "termine"])

    def test_type_conversions(self):
        result = self.run_program(
            "afficher(entier(\"42\"))\n"
            "afficher(decimal(\"2.5\"))\n"
            "afficher(texte(12))\n"
            "afficher(booleen(1))\n"
            "afficher(type_de(nul))\n"
        )
        self.assertEqual(result, ["42", "2.5", "12", "vrai", "nul"])

    def test_type_checks(self):
        result = self.run_program(
            "afficher(est_nombre(12))\n"
            "afficher(est_texte(\"PyQ\"))\n"
            "afficher(est_liste([]))\n"
            "afficher(est_tuple((1, 2)))\n"
            "afficher(est_dictionnaire({}))\n"
            "afficher(est_booleen(vrai))\n"
            "afficher(est_nul(nul))\n"
        )
        self.assertEqual(result, ["vrai"] * 7)

    def test_sets(self):
        result = self.run_program(
            "a = ensemble([1, 2, 2, 3])\n"
            "b = ensemble([3, 4])\n"
            "afficher(a.taille())\n"
            "afficher(taille(a))\n"
            "afficher(somme(a))\n"
            "afficher(minimum(a))\n"
            "afficher(maximum(a))\n"
            "afficher(a.union(b))\n"
            "afficher(a.intersection(b))\n"
            "afficher(a.difference(b))\n"
        )
        self.assertEqual(result, ["3", "3", "6", "1", "3", "{1, 2, 3, 4}", "{3}", "{1, 2}"])


    def test_higher_order_functions(self):
        result = self.run_program(
            "fonction doubler(nombre):\n"
            "    retourner nombre * 2\n"
            "fonction est_pair(nombre):\n"
            "    retourner nombre % 2 == 0\n"
            "fonction additionner(a, b):\n"
            "    retourner a + b\n"
            "afficher(transformer(doubler, [1, 2, 3]))\n"
            "afficher(filtrer(est_pair, [1, 2, 3, 4]))\n"
            "afficher(reduire(additionner, [1, 2, 3, 4]))\n"
            "afficher(appliquer(doubler, 5))\n"
            "afficher(est_fonction(doubler))\n"
            "afficher(est_ensemble(ensemble([1, 2])))\n"
        )
        self.assertEqual(
            result,
            ["[2, 4, 6]", "[2, 4]", "10", "10", "vrai", "vrai"]
        )

    def test_anonymous_functions(self):
        result = self.run_program(
            "afficher(transformer(anonyme(x): x * 3, [1, 2, 3]))\n"
            "afficher(filtrer(anonyme(x): x > 1, [1, 2, 3]))\n"
            "afficher(appliquer(anonyme(x): x + 4, 3))\n"
            "afficher(est_fonction(anonyme(x): x))\n"
        )
        self.assertEqual(result, ["[3, 6, 9]", "[2, 3]", "7", "vrai"])

    def test_named_arguments_after_invocation_refactor(self):
        result = self.run_program(
            "fonction saluer(nom, message=\"Salut\"):\n"
            "    retourner message + \" \" + nom\n"
            "afficher(saluer(nom=\"PyQ\"))\n"
        )
        self.assertEqual(result, ["Salut PyQ"])

    def test_collection_truth_functions(self):
        result = self.run_program(
            "afficher(tous([vrai, 1, \"ok\"]))\n"
            "afficher(tous([vrai, faux]))\n"
            "afficher(au_moins_un([faux, 0, 2]))\n"
            "afficher(au_moins_un([]))\n"
            "afficher(tous([]))\n"
        )
        self.assertEqual(result, ["vrai", "faux", "vrai", "faux", "vrai"])

    def test_math_functions(self):
        result = self.run_program(
            "afficher(arrondir(sinus(0), 5))\n"
            "afficher(arrondir(cosinus(0), 5))\n"
            "afficher(degres(3.141592653589793))\n"
            "afficher(radians(180))\n"
            "afficher(logarithme(100, 10))\n"
            "afficher(arrondir(exponentielle(1), 5))\n"
        )
        self.assertEqual(result, ["0", "1", "180", "3.141592653589793", "2", "2.71828"])

    def test_collection_constructors_and_helpers(self):
        result = self.run_program(
            "afficher(liste())\n"
            "afficher(liste((1, 2)))\n"
            "afficher(tuple([3, 4]))\n"
            "afficher(dictionnaire([(\"nom\", \"PyQ\")]))\n"
            "afficher(enumerer([\"a\", \"b\"]))\n"
            "afficher(trier([3, 1, 2]))\n"
            "afficher(trier([3, 1, 2], vrai))\n"
            "afficher(inverser([1, 2, 3]))\n"
        )
        self.assertEqual(
            result,
            ["[]", "[1, 2]", "(3, 4)", "{nom: PyQ}", "[(0, a), (1, b)]", "[1, 2, 3]", "[3, 2, 1]", "[3, 2, 1]"]
        )

    def test_set_display(self):
        result = self.run_program(
            "valeurs = ensemble([3, 1, 2])\n"
            "afficher(valeurs)\n"
            "afficher(texte(valeurs))\n"
        )
        self.assertEqual(result, ["{1, 2, 3}", "{1, 2, 3}"])

    def test_tuple_methods(self):
        result = self.run_program(
            "valeurs = (1, 2, 2, 3)\n"
            "afficher(valeurs.taille())\n"
            "afficher(valeurs.compter(2))\n"
            "afficher(valeurs.position(3))\n"
            "afficher(valeurs.inverser())\n"
        )
        self.assertEqual(result, ["4", "2", "3", "(3, 2, 2, 1)"])

    def test_classes_instances_methods_and_inheritance(self):
        result = self.run_program(
            "classe Animal:\n"
            "    fonction initialiser(self, nom):\n"
            "        self.nom = nom\n"
            "    fonction parler(self):\n"
            "        retourner \"Bonjour \" + self.nom\n"
            "classe Chien(Animal):\n"
            "    fonction parler(self):\n"
            "        retourner \"Wouf \" + self.nom\n"
            "animal = Animal(\"Milo\")\n"
            "chien = Chien(\"Rex\")\n"
            "afficher(animal.parler())\n"
            "afficher(chien.parler())\n"
            "chien.age = 3\n"
            "afficher(chien.age)\n"
            "afficher(est_fonction(Animal.parler))\n"
            "afficher(est_classe(Animal))\n"
            "afficher(est_instance(chien))\n"
            "afficher(type_de(chien))\n"
            "Chien.espece = \"canidé\"\n"
            "afficher(chien.espece)\n"
            "afficher(est_de(chien, Animal))\n"
            "afficher(est_de(chien, Chien))\n"
            "afficher(sous_classe(Chien, Animal))\n"
            "afficher(sous_classe(Animal, Chien))\n"
        )
        self.assertEqual(result, ["Bonjour Milo", "Wouf Rex", "3", "vrai", "vrai", "vrai", "instance", "canidé", "vrai", "vrai", "vrai", "faux"])

    def test_class_constructor_named_and_default_arguments(self):
        result = self.run_program(
            "classe Profil:\n"
            "    fonction initialiser(self, nom, actif=vrai):\n"
            "        self.nom = nom\n"
            "        self.actif = actif\n"
            "profil = Profil(nom=\"PyQ\")\n"
            "afficher(profil.nom)\n"
            "afficher(profil.actif)\n"
            "autre = Profil(actif=faux, nom=\"Projet\")\n"
            "afficher(autre.nom)\n"
            "afficher(autre.actif)\n"
        )
        self.assertEqual(result, ["PyQ", "vrai", "Projet", "faux"])

    def test_super_method_calls(self):
        result = self.run_program(
            "classe Animal:\n"
            "    fonction parler(self):\n"
            "        retourner \"Un son\"\n"
            "classe Chien(Animal):\n"
            "    fonction parler(self):\n"
            "        retourner super().parler() + \" puis Wouf\"\n"
            "chien = Chien()\n"
            "afficher(chien.parler())\n"
        )
        self.assertEqual(result, ["Un son puis Wouf"])

    def test_static_methods(self):
        result = self.run_program(
            "classe Calcul:\n"
            "    statique fonction doubler(nombre):\n"
            "        retourner nombre * 2\n"
            "calcul = Calcul()\n"
            "afficher(Calcul.doubler(5))\n"
            "afficher(calcul.doubler(7))\n"
        )
        self.assertEqual(result, ["10", "14"])

    def test_property_setters(self):
        result = self.run_program(
            "classe Rectangle:\n"
            "    fonction initialiser(self, largeur):\n"
            "        self._largeur = largeur\n"
            "    propriete fonction largeur(self):\n"
            "        retourner self._largeur\n"
            "    definir propriete largeur(self, valeur):\n"
            "        si valeur <= 0:\n"
            "            lever \\"La largeur doit être positive\\"\n"
            "        self._largeur = valeur\n"
            "rectangle = Rectangle(4)\n"
            "afficher(rectangle.largeur)\n"
            "rectangle.largeur = 7\n"
            "afficher(rectangle.largeur)\n"
        )
        self.assertEqual(result, ["4", "7"])

    def test_class_methods(self):
        result = self.run_program(
            "classe Personne:\n"
            "    fonction initialiser(self, nom):\n"
            "        self.nom = nom\n"
            "    classe fonction creer(cls, nom):\n"
            "        retourner cls(nom)\n"
            "classe Etudiant(Personne):\n"
            "    fonction initialiser(self, nom):\n"
            "        self.nom = nom + \" (étudiant)\"\n"
            "personne = Personne.creer(\"Nolan\")\n"
            "etudiant = Etudiant.creer(\"Milo\")\n"
            "autre = personne.creer(\"Léa\")\n"
            "afficher(personne.nom)\n"
            "afficher(etudiant.nom)\n"
            "afficher(autre.nom)\n"
            "afficher(type_de(personne))\n"
            "afficher(type_de(etudiant))\n"
        )
        self.assertEqual(
            result,
            ["Nolan", "Milo (étudiant)", "Léa", "instance", "instance"]
        )
    def test_iterators(self):
        result = self.run_program(
            "it = iterer([10, 20])\n"
            "afficher(est_iterateur(it))\n"
            "afficher(est_parcourable(\"PyQ\"))\n"
            "afficher(suivant(it))\n"
            "afficher(suivant(it))\n"
            "afficher(suivant(it, \"fini\"))\n"
            "afficher(type_de(iterer((1, 2))))\n"
        )
        self.assertEqual(result, ["vrai", "vrai", "10", "20", "fini", "iterateur"])

    def test_computed_properties(self):
        result = self.run_program(
            "classe Rectangle:\n"
            "    fonction initialiser(self, largeur, hauteur):\n"
            "        self.largeur = largeur\n"
            "        self.hauteur = hauteur\n"
            "    propriete fonction aire(self):\n"
            "        retourner self.largeur * self.hauteur\n"
            "rectangle = Rectangle(4, 5)\n"
            "afficher(rectangle.aire)\n"
        )
        self.assertEqual(result, ["20"])

    def test_list_and_dictionary_methods(self):
        result = self.run_program(
            "liste = [3, 1, 2]\n"
            "liste.trier()\n"
            "afficher(liste)\n"
            "profil = {\"nom\": \"PyQ\"}\n"
            "afficher(profil.obtenir(\"nom\"))\n"
            "afficher(profil.cles())\n"
        )
        self.assertEqual(result, ["[1, 2, 3]", "PyQ", "[nom]"])


    def test_assertions_and_numeric_helpers(self):
        result = self.run_program(
            "affirmer(2 + 2 == 4)\\n"
            "afficher(est_pair(8))\\n"
            "afficher(est_impair(7))\\n"
            "afficher(quotient_reste(17, 5))\\n"
            "afficher(moyenne([2, 4, 6]))\\n"
            "afficher(mediane([9, 1, 5]))\\n"
            "afficher(mediane([1, 2, 3, 4]))\\n"
            "afficher(etendue([2, 8, 4]))\\n"
        )
        self.assertEqual(
            result,
            ["vrai", "vrai", "(3, 2)", "4", "5", "2.5", "6"]
        )

    def test_assertion_failure_message(self):
        output = io.StringIO()
        interpreter = Interpreter()
        with contextlib.redirect_stdout(output):
            tokens = Lexer('affirmer(faux, "échec attendu")\\n').tokenize()
            program = Parser(tokens).parse()
            with self.assertRaisesRegex(Exception, "échec attendu"):
                interpreter.execute(program)


    def test_number_theory_functions(self):
        result = self.run_program(
            "afficher(pgcd(48, 18))\\n"
            "afficher(ppcm(12, 18))\\n"
            "afficher(puissance_modulaire(2, 10, 1000))\\n"
            "afficher(est_premier(29))\\n"
            "afficher(est_premier(21))\\n"
            "afficher(diviseurs(12))\\n"
            "afficher(nombres_premiers(12))\\n"
        )
        self.assertEqual(
            result,
            ["6", "36", "24", "vrai", "faux", "[1, 2, 3, 4, 6, 12]", "[2, 3, 5, 7, 11]"]
        )


    def test_json_text_round_trip(self):
        result = self.run_program(
            "source = {\\"nom\\": \\"PyQ\\", \\"actif\\": vrai, \\"valeurs\\": [1, 2, 3]}\\n"
            "contenu = json_texte(source)\\n"
            "copie = lire_json_texte(contenu)\\n"
            "afficher(copie[\\"nom\\"])\\n"
            "afficher(copie[\\"actif\\"])\\n"
            "afficher(copie[\\"valeurs\\"])\\n"
        )
        self.assertEqual(result, ["PyQ", "vrai", "[1, 2, 3]"])

    def test_json_file_round_trip(self):
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as directory:
            interpreter = Interpreter(base_dir=directory)
            source = (
                "donnees = {\\"nom\\": \\"PyQ\\", \\"version\\": 1}\\n"
                "écrire_json(\\"donnees.json\\", donnees)\\n"
                "recharge = lire_json(\\"donnees.json\\")\\n"
                "afficher(recharge[\\"nom\\"])\\n"
                "afficher(recharge[\\"version\\"])\\n"
            )
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                program = Parser(Lexer(source).tokenize()).parse()
                interpreter.execute(program)
            self.assertEqual(output.getvalue().splitlines(), ["PyQ", "1"])
            self.assertTrue((Path(directory) / "donnees.json").exists())


    def test_random_functions(self):
        result = self.run_program(
            "valeur = aleatoire()\\n"
            "afficher(valeur >= 0 et valeur < 1)\\n"
            "entier = aleatoire_entier(3, 7)\\n"
            "afficher(entier >= 3 et entier <= 7)\\n"
            "choix = choisir([10, 20, 30])\\n"
            "afficher(choix dans [10, 20, 30])\\n"
            "melange = melanger([1, 2, 3, 4])\\n"
            "afficher(taille(melange))\\n"
            "afficher(somme(melange))\\n"
        )
        self.assertEqual(result, ["vrai", "vrai", "vrai", "4", "10"])


    def test_filesystem_helpers(self):
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as directory:
            interpreter = Interpreter(base_dir=directory)
            source = (
                "creer_dossier(\\"documents\\")\\n"
                "écrire_fichier(\\"documents/note.txt\\", \\"bonjour\\")\\n"
                "afficher(chemin_existe(\\"documents/note.txt\\"))\\n"
                "afficher(est_fichier(\\"documents/note.txt\\"))\\n"
                "afficher(est_dossier(\\"documents\\"))\\n"
                "afficher(nom_fichier(\\"documents/note.txt\\"))\\n"
                "afficher(extension_fichier(\\"documents/note.txt\\"))\\n"
                "afficher(chemin_parent(\\"documents/note.txt\\"))\\n"
                "afficher(lister_fichiers(\\"documents\\"))\\n"
                "supprimer_fichier(\\"documents/note.txt\\")\\n"
                "afficher(chemin_existe(\\"documents/note.txt\\"))\\n"
            )
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                program = Parser(Lexer(source).tokenize()).parse()
                interpreter.execute(program)
            self.assertEqual(
                output.getvalue().splitlines(),
                ["vrai", "vrai", "vrai", "note.txt", ".txt", "documents", "['note.txt']", "faux"]
            )
            self.assertTrue((Path(directory) / "documents").is_dir())


    def test_enumerer_with_start_index(self):
        result = self.run_program(
            "afficher(enumerer([\\\"a\\\", \\\"b\\\", \\\"c\\\"], 5))\n"
            "afficher(enumerer(\\\"PyQ\\\"))\n"
        )
        self.assertEqual(
            result,
            ["[(5, a), (6, b), (7, c)]", "[(0, P), (1, y), (2, Q)]"]
        )

    def test_collection_utilities(self):
        result = self.run_program(
            "afficher(zipper([1, 2, 3], [\\"a\\", \\"b\\"]))\\n"
            "afficher(aplatir([[1, 2], [3], 4, (5, 6)]))\\n"
            "afficher(regrouper([1, 2, 3, 4, 5], 2))\\n"
            "afficher(premier([10, 20, 30]))\\n"
            "afficher(dernier([10, 20, 30]))\\n"
        )
        self.assertEqual(
            result,
            ["[(1, 'a'), (2, 'b')]", "[1, 2, 3, 4, 5, 6]", "[[1, 2], [3, 4], [5]]", "10", "30"]
        )


    def test_date_functions(self):
        result = self.run_program(
            "afficher(ajouter_jours(\\"2024-02-28\\", 2))\\n"
            "afficher(difference_jours(\\"2024-01-01\\", \\"2024-01-31\\"))\\n"
            "afficher(formater_date(\\"2024-12-25\\", \\"%d/%m/%Y\\"))\\n"
            "afficher(date_depuis_texte(\\"25/12/2024\\", \\"%d/%m/%Y\\"))\\n"
        )
        self.assertEqual(
            result,
            ["2024-03-01", "30", "25/12/2024", "2024-12-25T00:00:00"]
        )

    def test_current_date_and_time_formats(self):
        result = self.run_program(
            "afficher(taille(date_actuelle()))\\n"
            "afficher(taille(heure_actuelle()))\\n"
            "afficher(taille(date_heure_actuelle()) > 10)\\n"
        )
        self.assertEqual(result, ["10", "8", "vrai"])


    def test_extended_string_methods(self):
        result = self.run_program(
            "texte = \"  bonjour monde  \"\n"
            "afficher(texte.rogner_gauche())\n"
            "afficher(texte.rogner_droite())\n"
            "afficher(texte.rogner())\n"
            "afficher(texte.remplir(20, \".\"))\n"
            "afficher(texte.partitionner(\" \"))\n"
            "afficher(\"un,deux,trois\".separer(\",\", 1))\n"
            "afficher(\"banane\".remplacer(\"a\", \"o\", 1))\n"
            "afficher(\"abracadabra\".rogner_gauche(\"ab\"))\n"
        )
        self.assertEqual(
            result,
            [
                "bonjour monde  ",
                "  bonjour monde",
                "bonjour monde",
                "  bonjour monde  ...",
                "(  bonjour,  , monde  )",
                "[un, deux,trois]",
                "bonone",
                "racadabra",
            ]
        )

if __name__ == "__main__":
    unittest.main()
