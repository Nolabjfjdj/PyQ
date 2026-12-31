import contextlib
import io
import unittest

from pyq.interpreter import Interpreter, PyQRuntimeError
from pyq.lexer import Lexer
from pyq.parser import Parser


class ExtendedLexingTests(unittest.TestCase):
    def run_program(self, source):
        output = io.StringIO()
        program = Parser(Lexer(source).tokenize()).parse()
        with contextlib.redirect_stdout(output):
            Interpreter().execute(program)
        return output.getvalue().splitlines()

    def test_single_quotes_and_escaped_quotes(self):
        self.assertEqual(
            self.run_program("afficher('PyQ')\nafficher('l\\'été')\n"),
            ["PyQ", "l'été"],
        )

    def test_common_and_unicode_escapes(self):
        self.assertEqual(
            self.run_program('afficher("a\\tb")\nafficher("caf\\u00e9")\n'),
            ["a\tb", "café"],
        )

    def test_raw_strings_preserve_backslashes(self):
        self.assertEqual(
            self.run_program('afficher(r"a\\nb")\n'),
            [r"a\nb"],
        )

    def test_triple_quoted_multiline_string(self):
        source = "message = '''premier\nsecond\ntroisième'''\nafficher(message)\n"
        self.assertEqual(
            self.run_program(source),
            ["premier", "second", "troisième"],
        )

    def test_python_numeric_literal_forms(self):
        self.assertEqual(
            self.run_program(
                "afficher(0xff + 0b10 + 0o7)\n"
                "afficher(1_000 + 1.25e2)\n"
                "afficher(3.5j + 1j)\n"
            ),
            ["264", "1125.0", "4.5j"],
        )

    def test_decimal_integer_literal_rejects_leading_zero(self):
        with self.assertRaisesRegex(SyntaxError, "Littéral numérique invalide"):
            Parser(Lexer("valeur = 0123\n").tokenize()).parse()
        self.assertEqual(self.run_program("afficher(0.000123)\nafficher(000)\n"), ["0.000123", "0"])

    def test_bytes_literals_and_indexing(self):
        self.assertEqual(self.run_program('valeur = b"PyQ"\nafficher(valeur)\nafficher(valeur[1])\n'), ["b'PyQ'", "121"])

    def test_indentation_uses_tab_stops_without_slicing_source_wrongly(self):
        self.assertEqual(
            self.run_program("si vrai:\n\tafficher('ok')\n"),
            ["ok"],
        )

    def test_unmatched_delimiters_are_reported(self):
        with self.assertRaisesRegex(SyntaxError, "inattendu"):
            Lexer("afficher([1, 2)\n").tokenize()

    def test_french_identity_operator_is_not_read_as_an_open_string(self):
        self.assertEqual(self.run_program("afficher(1 n'est pas 2)\n"), ["vrai"])

    def test_for_else_runs_after_normal_exhaustion(self):
        source = "pour valeur dans [1, 2]:\n    afficher(valeur)\nsinon:\n    afficher('fini')\n"
        self.assertEqual(self.run_program(source), ["1", "2", "fini"])

    def test_for_else_is_skipped_after_break(self):
        source = (
            "pour valeur dans [1, 2]:\n"
            "    interrompre\n"
            "sinon:\n"
            "    afficher('fini')\n"
            "afficher('sortie')\n"
        )
        self.assertEqual(self.run_program(source), ["sortie"])

    def test_while_else_runs_when_condition_becomes_false(self):
        source = (
            "compteur = 0\n"
            "tantque compteur < 2:\n"
            "    compteur += 1\n"
            "sinon:\n"
            "    afficher('fini')\n"
        )
        self.assertEqual(self.run_program(source), ["fini"])

    def test_for_loop_unpacks_bare_and_nested_targets(self):
        source = (
            "resultat = 0\n"
            "pour gauche, droite dans [(1, 2), (3, 4)]:\n"
            "    resultat += gauche + droite\n"
            "afficher(resultat)\n"
            "pour (a, (b, c)) dans [(5, (6, 7))]:\n"
            "    afficher(a + b + c)\n"
        )
        self.assertEqual(self.run_program(source), ["10", "18"])

    def test_for_loop_starred_target(self):
        source = (
            "pour premier, *reste dans [[1, 2, 3], [4, 5]]:\n"
            "    afficher(premier)\n"
            "    afficher(reste)\n"
        )
        self.assertEqual(self.run_program(source), ["1", "[2, 3]", "4", "[5]"])

    def test_bitwise_operators_and_precedence(self):
        self.assertEqual(
            self.run_program(
                "afficher(1 | 2 ^ 3 & 1)\n"
                "afficher(3 << 2 + 1)\n"
                "afficher(~1)\n"
                "valeur = 1\nvaleur <<= 3\nafficher(valeur)\n"
            ),
            ["3", "24", "-2", "8"],
        )
    def test_comparison_chains_evaluate_operands_once_and_in_order(self):
        source = (
            "fonction suivant_compte():\n"
            "    compteur = compteur + 1\n"
            "    retourner compteur\n"
            "compteur = 0\n"
            "afficher(1 < 2 < 3)\n"
            "afficher(1 < 3 < 2)\n"
            "afficher(suivant_compte() < suivant_compte() < suivant_compte())\n"
            "afficher(compteur)\n"
        )
        self.assertEqual(self.run_program(source), ["vrai", "faux", "vrai", "3"])

    def test_and_or_return_operands_like_python(self):
        self.assertEqual(
            self.run_program('afficher(0 ou "valeur")\nafficher(7 et "suite")\n'),
            ["valeur", "suite"],
        )

    def test_logical_not_has_python_comparison_precedence(self):
        self.assertEqual(
            self.run_program(
                "afficher(non 1 == 1)\n"
                "afficher(non 1 < 2 ou vrai)\n"
                "afficher(non faux et 3)\n"
            ),
            ["faux", "vrai", "3"],
        )

    def test_conditional_expression_and_nested_association(self):
        source = (
            "afficher('oui' si 3 > 2 sinon 'non')\n"
            "afficher('a' si faux sinon 'b' si vrai sinon 'c')\n"
            "valeurs = [x si x > 1 sinon 0 pour x dans [1, 2, 3]]\n"
            "afficher(valeurs)\n"
        )
        self.assertEqual(self.run_program(source), ["oui", "b", "[0, 2, 3]"])

    def test_conditional_expression_evaluates_only_the_selected_branch(self):
        source = (
            "compteur = 0\n"
            "fonction marquer(valeur):\n"
            "    compteur += 1\n"
            "    retourner valeur\n"
            "resultat = marquer(1) si vrai sinon marquer(2)\n"
            "afficher(resultat)\nafficher(compteur)\n"
        )
        self.assertEqual(self.run_program(source), ["1", "1"])

    def test_chained_assignment_evaluates_rhs_once(self):
        source = (
            "compteur = 0\n"
            "fonction valeur():\n"
            "    compteur += 1\n"
            "    retourner [7]\n"
            "a = b = c = valeur()\n"
            "afficher(compteur)\n"
            "afficher(a est b)\n"
            "afficher(b est c)\n"
        )
        self.assertEqual(self.run_program(source), ["1", "vrai", "vrai"])

    def test_augmented_assignment_to_index_and_nested_index(self):
        source = (
            "compteur = 0\n"
            "fonction index():\n"
            "    compteur += 1\n"
            "    retourner 0\n"
            "valeurs = [1]\n"
            "valeurs[index()] += 2\n"
            "matrice = [[3]]\n"
            "matrice[0][0] *= 4\n"
            "afficher(compteur)\nafficher(valeurs)\nafficher(matrice)\n"
        )
        self.assertEqual(self.run_program(source), ["1", "[3]", "[[12]]"])

    def test_augmented_assignment_to_dictionary_key(self):
        self.assertEqual(
            self.run_program('valeurs = {"x": 1}\nvaleurs["x"] += 4\nafficher(valeurs)\n'),
            ["{x: 5}"],
        )

    def test_set_literals_and_comprehensions(self):
        source = (
            "nombres = {3, 1, 3, 2}\n"
            "pairs = {n pour n dans [1, 2, 3, 4] si n % 2 == 0}\n"
            "afficher(nombres)\n"
            "afficher(pairs)\n"
            "afficher({})\n"
            "afficher(type_de({}))\n"
        )
        self.assertEqual(
            self.run_program(source),
            ["{1, 2, 3}", "{2, 4}", "{}", "dictionnaire"],
        )

    def test_nested_list_set_and_dict_comprehensions(self):
        source = (
            "paires = [(x, y) pour x dans [1, 2] pour y dans [3, 4] si y > x]\n"
            "sommes = {x + y pour x dans [1, 2] pour y dans [3, 4]}\n"
            "table = {x: y pour x dans [1, 2] pour y dans [x, x + 1]}\n"
            "afficher(paires)\nafficher(sommes)\nafficher(table)\n"
        )
        self.assertEqual(
            self.run_program(source),
            ["[(1, 3), (1, 4), (2, 3), (2, 4)]", "{4, 5, 6}", "{1: 2, 2: 3}"],
        )

    def test_comprehensions_accept_multiple_filters_per_clause(self):
        source = (
            "valeurs = [x pour x dans [1, 2, 3, 4, 5, 6] si x > 2 si x % 2 == 0]\n"
            "afficher(valeurs)\n"
        )
        self.assertEqual(self.run_program(source), ["[4, 6]"])

    def test_comprehension_unpacks_loop_targets(self):
        source = "sommes = [a + b pour a, b dans [(1, 2), (3, 4)]]\nafficher(sommes)\n"
        self.assertEqual(self.run_program(source), ["[3, 7]"])

    def test_starred_collection_and_mapping_displays(self):
        source = (
            "base = [2, 3]\n"
            "liste = [1, *base, 4]\n"
            "tuple = (0, *base, 5)\n"
            "ensemble = {*base, 4}\n"
            "options = {\"x\": 1}\n"
            "dictionnaire = {**options, \"y\": 2, **{\"x\": 3}}\n"
            "afficher(liste)\nafficher(tuple)\nafficher(ensemble)\nafficher(dictionnaire)\n"
        )
        self.assertEqual(
            self.run_program(source),
            ["[1, 2, 3, 4]", "(0, 2, 3, 5)", "{2, 3, 4}", "{x: 3, y: 2}"],
        )

    def test_display_expansions_report_wrong_types(self):
        with self.assertRaisesRegex(PyQRuntimeError, "parcourable"):
            self.run_program("valeurs = [*1]\n")
        with self.assertRaisesRegex(PyQRuntimeError, "attend un dictionnaire"):
            self.run_program("valeurs = {**[1]}\n")

    def test_tuple_assignment_unpacking_and_starred_targets(self):
        source = (
            "a, b = 1, 2\n"
            "premier, *milieu, dernier = [3, 4, 5, 6]\n"
            "debut, (gauche, droite) = [7, (8, 9)]\n"
            "afficher(a + b)\n"
            "afficher(milieu)\n"
            "afficher(premier + dernier)\n"
            "afficher(debut + gauche + droite)\n"
        )
        self.assertEqual(self.run_program(source), ["3", "[4, 5]", "9", "24"])

    def test_unpacking_length_mismatch_is_a_pyq_runtime_error(self):
        with self.assertRaisesRegex(Exception, "Déballage impossible"):
            self.run_program("a, b = [1]\n")


if __name__ == "__main__":
    unittest.main()
