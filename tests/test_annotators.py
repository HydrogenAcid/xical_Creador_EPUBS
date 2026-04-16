from __future__ import annotations

import unittest

from epub_creator.annotators import AnnotatorOptions, ManualAnnotator


class ManualAnnotatorTests(unittest.TestCase):
    def test_pairs_manual_blocks_with_source_blocks(self) -> None:
        annotator = ManualAnnotator()
        options = AnnotatorOptions(
            language="mandarin",
            mode="manual",
            manual_support="ni3 hao3\nhola\n\nwo3 hen3 hao3\nestoy bien",
        )

        blocks = annotator.annotate("你好\n\n我很好", options)

        self.assertEqual(len(blocks), 2)
        self.assertEqual(blocks[0].romanization, "ni3 hao3")
        self.assertEqual(blocks[0].meaning, "hola")
        self.assertEqual(blocks[1].meaning, "estoy bien")


if __name__ == "__main__":
    unittest.main()
