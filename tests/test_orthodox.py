import importlib.util
import shutil
import tempfile
import unittest
from contextlib import chdir
from pathlib import Path
from unittest.mock import patch

from build import main as builder


class OrthodoxVariantTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Exercise the same data and Python package layout as the release build.
        root = Path(__file__).resolve().parents[1]
        with chdir(root):
            data = builder.load_all()
        with tempfile.TemporaryDirectory() as temp, chdir(temp):
            package = Path("python/src/yitizi")
            package.mkdir(parents=True)
            with patch.object(builder, "load_all", return_value=data):
                builder.main()
            shutil.copyfile("yitizi.json", package / "yitizi.json")
            source = package / "yitizi.py"
            shutil.copyfile(root / source, source)
            spec = importlib.util.spec_from_file_location("yitizi", source)
            cls.api = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(cls.api)

    def test_simplifications_are_directional_for_orthodox_input(self):
        self.assertEqual(self.api.get("苧"), ["苎", "薴"])
        self.assertEqual(self.api.get_variants("苧"), ["苎"])
        self.assertEqual(self.api.get_variants("薴"), ["苧"])

    def test_equivalent_forms_remain_available(self):
        self.assertEqual(self.api.get_variants("和"), ["咊", "龢"])

    def test_unknown_character(self):
        self.assertEqual(self.api.get_variants("a"), [])
