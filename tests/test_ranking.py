import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ui.ranking import carregar_pontuacoes, salvar_pontuacao


class RankingModeTests(unittest.TestCase):
    def test_legacy_scores_stay_in_easy_mode(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ranking.txt"
            path.write_text("Ana|4\nBia|2\n", encoding="utf-8")

            with patch("ui.ranking.RANKING_PATH", path):
                self.assertEqual(
                    carregar_pontuacoes("facil"),
                    [("Ana", 4), ("Bia", 2)],
                )
                self.assertEqual(carregar_pontuacoes("dificil"), [])

    def test_scores_are_saved_and_ranked_separately_by_mode(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ranking.txt"

            with patch("ui.ranking.RANKING_PATH", path):
                self.assertTrue(salvar_pontuacao("Ana", 4, "facil"))
                self.assertTrue(salvar_pontuacao("Ana", 2, "dificil"))
                self.assertTrue(salvar_pontuacao("Bia", 3, "dificil"))
                self.assertFalse(salvar_pontuacao("Ana", 1, "dificil"))

                self.assertEqual(
                    carregar_pontuacoes("facil"),
                    [("Ana", 4)],
                )
                self.assertEqual(
                    carregar_pontuacoes("dificil"),
                    [("Bia", 3), ("Ana", 2)],
                )


if __name__ == "__main__":
    unittest.main()
