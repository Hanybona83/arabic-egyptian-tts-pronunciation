#!/usr/bin/env python3
"""Unit tests for the Bona Voice v2 text layer. Run: python3 -m unittest discover tests"""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from normalize_bona import normalize, int_words, num_words, TERMS

class TestRules(unittest.TestCase):
    def test_gaf_never_emitted(self):  # R1
        for s in ["جنيه", "مجمل الربح", "گنيه", "الاندماج والاستحواذ"]:
            self.assertNotIn("گ", normalize(s))
    def test_gineh_vocalized(self):  # R2
        self.assertIn("جِنِيه", normalize("ربح 96 مليون جنيه"))
        self.assertIn("قرش", normalize("29 جنيه و70 قرش"))
    def test_qaf_left_for_engine(self):  # R3
        out = normalize("أغلق عند نقطة")
        self.assertIn("نقطة", out)
        self.assertNotIn("نؤطة", out)
        self.assertIn("قايمة الدخل", normalize("قائمة الدخل"))
    def test_colloquial(self):  # R4
        out = normalize("الآن سوف نرى لماذا هذا الدرس الذي يربط النتائج")
        for w in ["دلوقتي", "هنشوف", "ليه", "ده", "اللي", "النتايج"]:
            self.assertIn(w, out)
    def test_acronyms(self):  # R5
        out = normalize("EBITDA وWACC وCET1 وEGX 30 وIFRS 18 وROE وNPL")
        for w in ["الإبيتدا", "الواك", "السي إي تي وَن",
                  "إي جي إكس تلاتين", "آي إف آر إس تمنتاشر"]:
            self.assertIn(w, out)
        self.assertNotRegex(out, r"[A-Za-z]")
    def test_numbers(self):  # R6
        cases = {"9%": "تسعة في الميّة", "17.5%": "سبعتاشر ونص في الميّة",
                 "0.8": "صفر فاصلة تمانية", "30,450": "تلاتين ألف وربعمية وخمسين",
                 "2027": "ألفين سبعة وعشرين", "9.1x": "تسعة وواحد من عشرة مرة",
                 "1.2 مليار": "مليار وميتين مليون", "-45": "سالب خمسة وأربعين",
                 "12.75%": "اتناشر وخمسة وسبعين من مية في الميّة"}
        for src, expect in cases.items():
            self.assertIn(expect, normalize(src), src)
    def test_int_words(self):
        self.assertEqual(int_words(0), "صفر")
        self.assertEqual(int_words(200), "ميتين")
        self.assertEqual(int_words(210), "ميتين وعشرة")
        self.assertEqual(int_words(1000000), "مليون")
        self.assertEqual(num_words("48.50"), "تمانية وأربعين ونص")
    def test_lexicon_size(self):
        self.assertGreaterEqual(len(TERMS), 160)
    def test_no_digits_survive_acceptance(self):
        path = Path(__file__).parent / "acceptance-sentences.txt"
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                out = normalize(line)
                self.assertNotRegex(out, r"\d", line)
                self.assertNotIn("گ", out)

if __name__ == "__main__":
    unittest.main()
