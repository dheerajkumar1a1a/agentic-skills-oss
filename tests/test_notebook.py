import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] /
                      "skills" / "notebook-documenter" / "scripts"))
from check_notebook import validate

CODE = {"cell_type": "code", "source": ["print(1)"], "outputs": [],
        "execution_count": None, "metadata": {}}
DOC = {"cell_type": "markdown", "source": [
    "<!-- notebook-documenter -->\n", "Objective\nMethods\nSources\nResults"],
       "metadata": {}}


class NotebookTests(unittest.TestCase):
    def setUp(self):
        self.original = {"cells": [copy.deepcopy(CODE)], "metadata": {}}
        self.documented = {"cells": [copy.deepcopy(DOC), copy.deepcopy(CODE)],
                           "metadata": {}}

    def test_valid(self):
        self.assertEqual(validate(self.original, self.documented), 1)

    def test_missing_doc(self):
        with self.assertRaises(ValueError):
            validate(self.original, self.original)

    def test_modified_code(self):
        self.documented["cells"][1]["source"] = ["print(2)"]
        with self.assertRaises(ValueError):
            validate(self.original, self.documented)

    def test_changed_output(self):
        self.documented["cells"][1]["outputs"] = [{"text": "1"}]
        with self.assertRaises(ValueError):
            validate(self.original, self.documented)

    def test_metadata_change(self):
        self.documented["metadata"]["unexpected"] = True
        with self.assertRaises(ValueError):
            validate(self.original, self.documented)

    def test_empty_notebook(self):
        self.assertEqual(validate({"cells": []}, {"cells": []}), 0)

    def test_extra_doc(self):
        self.documented["cells"].append(copy.deepcopy(DOC))
        with self.assertRaises(ValueError):
            validate(self.original, self.documented)

    def test_missing_section(self):
        self.documented["cells"][0]["source"] = ["<!-- notebook-documenter -->", "Objective"]
        with self.assertRaises(ValueError):
            validate(self.original, self.documented)


if __name__ == "__main__":
    unittest.main()
