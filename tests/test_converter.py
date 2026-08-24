import unittest

from neo_cmepa import NeoCMEPAConverter


class ConverterTests(unittest.TestCase):
    def setUp(self):
        self.converter = NeoCMEPAConverter()

    def convert(self, text, **options):
        converted, _ = self.converter.convert_text(text, **options)
        return converted

    def test_readme_example_matches_converter(self):
        source = "/swɛt sɔŋ fal al knixt gnat ʍeːl wɔːrd rɛːd rɔːtə faːdər θaŋk ja aɪ aʊ ʒa/"
        expected = "Сwэt σɔң fаll аll κνіkht g'nаt hwéll wòрd рαιd рò'tă fα'dăр θаңk yа ай аў žа"
        self.assertEqual(self.convert(source), expected)

    def test_contextual_consonants(self):
        self.assertEqual(self.convert("/sa sta as hɔrs/"), "Σа сtа аß hɔрß")
        self.assertEqual(self.convert("/fa af af.a a.fa/"), "Fа аff аff'а а'fа")
        self.assertEqual(self.convert("/la al ɫa aɫ al.a a.la/"), "Lа аll lа аll аll'а а'lа")

    def test_contextual_glides(self):
        self.assertEqual(self.convert("/ja nja aj aɪ ɔɪ ajm/"), "Yа nyа ай ай ɔй айm")
        self.assertEqual(self.convert("/wa aw aʊ awt ʍa/"), "Wа аў аў аўt hwа")

    def test_version_29_cluster_and_undertie_rules(self):
        self.assertEqual(self.convert("/knɪxt gnat/"), "Κνіkht g'nаt")
        self.assertEqual(self.convert("/a‿ta/"), "А'tа")

    def test_optional_repairs_are_off_by_default(self):
        self.assertEqual(self.convert("/a pa/"), "А pа")
        self.assertEqual(self.convert("/aj a/"), "Ай а")
        self.assertEqual(self.convert("/ak a/"), "Аk а")

    def test_resyllabification(self):
        self.assertEqual(
            self.convert("/a pa/", resyllabify_output=True),
            "Аp'а",
        )

    def test_diphthong_glide_gemination(self):
        self.assertEqual(
            self.convert("/aj a/", geminate_diphthong_glides=True),
            "Ай'yа",
        )

    def test_universal_gemination_and_fallback(self):
        self.assertEqual(
            self.convert("/ak a/", universal_gemination=True),
            "Аk'kа",
        )
        self.assertEqual(
            self.convert("/ak ta/", universal_gemination=True),
            "Аck tа",
        )

    def test_notes_reset_between_calls(self):
        _, first_notes = self.converter.convert_text("/aɪ/")
        _, second_notes = self.converter.convert_text("/a/")
        self.assertTrue(first_notes)
        self.assertEqual(second_notes, [])


if __name__ == "__main__":
    unittest.main()
