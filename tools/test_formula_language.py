from datetime import datetime, timezone
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
import json
import unittest

from formula_language import (
    BLANK, FormulaContext, FormulaError, FormulaSyntaxError,
    evaluate_formula, find_circular_dependencies, parse_formula,
)

F1 = "550e8400-e29b-41d4-a716-446655440001"
F2 = "550e8400-e29b-41d4-a716-446655440002"


class FormulaParserTests(unittest.TestCase):
    def test_precedence_and_associativity_vectors(self):
        vectors = {
            "1+2*3": Decimal(7),
            "(1+2)*3": Decimal(9),
            "2^3^2": Decimal(512),
            "-2^2": Decimal(-4),
            "2^-2": Decimal("0.25"),
            '"a"&"b"&"c"': "abc",
        }
        for formula, expected in vectors.items():
            with self.subTest(formula=formula):
                self.assertEqual(evaluate_formula(formula), expected)

    def test_comparison_chaining_is_rejected(self):
        with self.assertRaises(FormulaSyntaxError):
            parse_formula("1<2<3")

    def test_leading_zero_and_leading_equals_are_rejected(self):
        for formula in ("01+2", "=1+2"):
            with self.subTest(formula=formula):
                with self.assertRaises(FormulaSyntaxError):
                    parse_formula(formula)

    def test_unpaired_surrogate_escape_is_rejected(self):
        with self.assertRaises(FormulaSyntaxError):
            parse_formula(r'"\uD800"')

    def test_string_escape(self):
        self.assertEqual(evaluate_formula('CONCAT("a\\\"b","c")'), 'a"bc')

    def test_references_bind_to_ids_and_named_ranges(self):
        context = FormulaContext(
            fields={F1: Decimal(5)},
            tables={("Tasks", F2): [Decimal(2), Decimal(3)]},
            ranges={"Numbers": [Decimal(4), Decimal(6)]},
        )
        self.assertEqual(evaluate_formula(f"[@{F1}]+1", context), Decimal(6))
        self.assertEqual(evaluate_formula(f"Tasks[{F2}]", context), [Decimal(2), Decimal(3)])
        self.assertEqual(evaluate_formula("SUM(Numbers)", context), Decimal(10))

    def test_missing_references_return_stable_errors(self):
        with self.assertRaises(FormulaError) as caught:
            evaluate_formula("MissingRange")
        self.assertEqual(caught.exception.code, "#NAME?")
        self.assertIs(evaluate_formula(f"[@{F1}]"), BLANK)


class FormulaEvaluationTests(unittest.TestCase):
    def test_arithmetic_and_decimal_precision(self):
        self.assertEqual(evaluate_formula("0.1+0.2"), Decimal("0.3"))
        self.assertEqual(evaluate_formula("1/3"), Decimal("0.3333333333333333333333333333333333"))

    def test_formula_errors(self):
        cases = {
            "1/0": "#DIV/0!",
            '"x"+1': "#VALUE!",
            "UNKNOWN(1)": "#NAME?",
            "2^1.5": "#NUM!",
            "LEFT(" + '"x"' + ",-1)": "#VALUE!",
        }
        for formula, code in cases.items():
            with self.subTest(formula=formula):
                with self.assertRaises(FormulaError) as caught:
                    evaluate_formula(formula)
                self.assertEqual(caught.exception.code, code)

    def test_lazy_logic_and_error_handling(self):
        self.assertEqual(evaluate_formula("IF(TRUE,7,1/0)"), Decimal(7))
        self.assertEqual(evaluate_formula("IFERROR(1/0,9)"), Decimal(9))
        self.assertEqual(evaluate_formula("AND(FALSE,1/0=0)"), False)
        self.assertEqual(evaluate_formula("OR(TRUE,1/0=0)"), True)

    def test_aggregate_and_conditional_functions(self):
        context = FormulaContext(ranges={"N": [Decimal(1), Decimal(2), Decimal(3), BLANK], "M": [Decimal(1), Decimal(2), Decimal(3), BLANK, "x"]})
        self.assertEqual(evaluate_formula("SUM(N)", context), Decimal(6))
        self.assertEqual(evaluate_formula("AVERAGE(1,2,3)", context), Decimal(2))
        self.assertEqual(evaluate_formula("COUNT(M)", context), Decimal(3))
        self.assertEqual(evaluate_formula("COUNTA(M)", context), Decimal(4))
        self.assertEqual(evaluate_formula("SUMIF(N,2)", context), Decimal(2))
        self.assertEqual(evaluate_formula("COUNTIF(N,2)", context), Decimal(1))
        self.assertEqual(evaluate_formula("AVERAGEIF(N,2)", context), Decimal(2))

    def test_lookup_functions_are_exact_and_one_based(self):
        context = FormulaContext(ranges={"N": [Decimal(10), Decimal(20)], "R": ["a", "b"]})
        self.assertEqual(evaluate_formula("LOOKUP(20,N,R)", context), "b")
        self.assertEqual(evaluate_formula("MATCH(10,N)", context), Decimal(1))
        self.assertEqual(evaluate_formula("INDEX(N,2)", context), Decimal(20))
        with self.assertRaises(FormulaError) as caught:
            evaluate_formula("LOOKUP(99,N,R)", context)
        self.assertEqual(caught.exception.code, "#N/A")

    def test_text_functions(self):
        self.assertEqual(evaluate_formula('CONCAT(LOWER("ABC"),UPPER("de"))'), "abcDE")
        self.assertEqual(evaluate_formula('TRIM("  a   b  ")'), "a b")
        self.assertEqual(evaluate_formula('MID("Formora",2,3)'), "orm")
        self.assertEqual(evaluate_formula('RIGHT("Formora",3)'), "ora")
        self.assertEqual(evaluate_formula('LEN("Formora")'), Decimal(7))

    def test_date_and_time_functions(self):
        from datetime import date
        self.assertEqual(evaluate_formula("DATE(2026,12,24)"), date(2026, 12, 24))
        self.assertEqual(evaluate_formula('DATEVALUE("2026-12-24")'), date(2026, 12, 24))
        self.assertEqual(evaluate_formula('TIMEVALUE("12:30:15")').isoformat(), "12:30:15")
        self.assertEqual(evaluate_formula("YEAR(DATE(2026,12,24))"), Decimal(2026))
        self.assertEqual(evaluate_formula("SECOND(TIME(12,0,59.1234567))"), Decimal("59.123456"))
        with self.assertRaises(FormulaError) as caught:
            evaluate_formula("DATE(2026,2,30)")
        self.assertEqual(caught.exception.code, "#VALUE!")

    def test_today_and_now_use_explicit_calculation_context(self):
        context = FormulaContext(
            calculation_instant=datetime(2026, 12, 24, 12, 0, tzinfo=timezone.utc),
            timezone="+07:00",
        )
        self.assertEqual(evaluate_formula("TODAY()", context).isoformat(), "2026-12-24")
        self.assertEqual(evaluate_formula("NOW()", context).isoformat(), "2026-12-24T19:00:00+07:00")
        with self.assertRaises(FormulaError):
            evaluate_formula("NOW()")

    def test_ifs_and_strict_boolean_conditions(self):
        self.assertEqual(evaluate_formula("IFS(FALSE,1,TRUE,2,3)"), Decimal(2))
        with self.assertRaises(FormulaError) as caught:
            evaluate_formula("IF(1,2,3)")
        self.assertEqual(caught.exception.code, "#VALUE!")

    def test_decimal_exponent_bounds(self):
        self.assertEqual(evaluate_formula("10^6144"), Decimal("1E+6144"))
        with self.assertRaises(FormulaError) as caught:
            evaluate_formula("10^6145")
        self.assertEqual(caught.exception.code, "#NUM!")

    def test_cycle_detection_marks_cycle_and_dependents(self):
        graph = {"A": ["B"], "B": ["C"], "C": ["A"], "D": ["A"], "E": []}
        self.assertEqual(find_circular_dependencies(graph), {"A", "B", "C", "D"})

    def test_published_formula_vectors(self):
        repository = Path(__file__).parents[1]
        vectors = json.loads((repository / "conformance/sheet/formula-vectors.json").read_text(encoding="utf-8"))
        for case in vectors["cases"]:
            with self.subTest(case=case["id"]):
                if case.get("error"):
                    with self.assertRaises(FormulaError) as caught:
                        evaluate_formula(case["formula"])
                    self.assertEqual(caught.exception.code, case["error"])
                else:
                    self.assertEqual(str(evaluate_formula(case["formula"])), case["expected"])


if __name__ == "__main__":
    unittest.main()
