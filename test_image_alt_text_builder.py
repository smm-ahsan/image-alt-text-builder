import unittest

from image_alt_text_builder import (
    build_variants,
    clean_text,
    quality_warnings,
    score_variant,
    trim_to_length,
)


class TestCleanText(unittest.TestCase):
    def test_collapses_whitespace(self):
        self.assertEqual(clean_text("  grilled   sea  bass "), "grilled sea bass")

    def test_empty_input(self):
        self.assertEqual(clean_text(""), "")
        self.assertEqual(clean_text(None), "")


class TestTrimToLength(unittest.TestCase):
    def test_short_text_unchanged(self):
        self.assertEqual(trim_to_length("sea bass", 125), "sea bass")

    def test_trims_at_word_boundary(self):
        result = trim_to_length("grilled sea bass with lemon and herbs", 20)
        self.assertLessEqual(len(result), 20)
        self.assertFalse(result.endswith(" "))

    def test_invalid_max_length(self):
        with self.assertRaises(ValueError):
            trim_to_length("sea bass", 0)


class TestBuildVariants(unittest.TestCase):
    def test_builds_up_to_three_variants(self):
        variants = build_variants(
            subject="grilled sea bass with lemon",
            context="served on a terrace in Valletta",
            keyword="seafood restaurant Malta",
            brand="Harbour Kitchen",
        )
        self.assertEqual(len(variants), 3)
        self.assertEqual(len(set(v.lower() for v in variants)), 3)

    def test_keyword_included_once(self):
        variants = build_variants(
            subject="grilled sea bass",
            keyword="seafood restaurant Malta",
        )
        for variant in variants:
            self.assertEqual(variant.lower().count("seafood restaurant malta"), 1)

    def test_no_duplication_of_brand_or_context(self):
        variants = build_variants(
            subject="Harbour Kitchen grilled sea bass",
            context="grilled sea bass",
            brand="Harbour Kitchen",
        )
        for variant in variants:
            self.assertEqual(variant.lower().count("harbour kitchen"), 1)

    def test_respects_max_length(self):
        variants = build_variants(
            subject="a very long description of a grilled sea bass dish with lemon herbs and salad",
            context="served on a sunny terrace overlooking the harbour in Valletta Malta",
            keyword="seafood restaurant Malta",
            brand="Harbour Kitchen",
            max_length=60,
        )
        for variant in variants:
            self.assertLessEqual(len(variant), 60)

    def test_empty_subject_rejected(self):
        with self.assertRaises(ValueError):
            build_variants(subject="   ")

    def test_small_max_length_rejected(self):
        with self.assertRaises(ValueError):
            build_variants(subject="sea bass", max_length=10)

    def test_subject_only_single_variant(self):
        variants = build_variants(subject="grilled sea bass")
        self.assertEqual(variants, ["Grilled sea bass"])


class TestQualityWarnings(unittest.TestCase):
    def test_warns_on_image_of_prefix(self):
        warnings = quality_warnings("Image of a grilled sea bass")
        self.assertTrue(any("image of" in w.lower() for w in warnings))

    def test_warns_on_repeated_keyword(self):
        warnings = quality_warnings(
            "seafood Malta, best seafood Malta dish",
            keyword="seafood Malta",
        )
        self.assertTrue(any("repeated" in w.lower() for w in warnings))

    def test_warns_when_over_max_length(self):
        warnings = quality_warnings("x" * 130, max_length=125)
        self.assertTrue(any("exceeds" in w.lower() for w in warnings))

    def test_clean_text_has_no_warnings(self):
        warnings = quality_warnings(
            "Grilled sea bass with lemon on a terrace in Valletta",
            keyword="seafood",
        )
        self.assertEqual(warnings, [])


class TestScoreVariant(unittest.TestCase):
    def test_good_variant_scores_high(self):
        score = score_variant(
            "Grilled sea bass with lemon served on a terrace in Valletta"
        )
        self.assertGreaterEqual(score, 90)

    def test_redundant_prefix_scores_lower(self):
        good = score_variant("Grilled sea bass with lemon on a terrace")
        bad = score_variant("Image of grilled sea bass with lemon on a terrace")
        self.assertLess(bad, good)


if __name__ == "__main__":
    unittest.main()
