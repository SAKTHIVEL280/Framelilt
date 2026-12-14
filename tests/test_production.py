import io
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "framelilt/scripts"))
import assets
from diction import DEFAULTS, dictionary, plan, synthesis


class Production(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        (self.root / "assets").mkdir()
        (self.root / "studio.json").write_text('{"brand":"Demo"}')

    def test_dictionary(self):
        beat = {"say":"OpenAI APIs. CLI CSS CLIent git npm GitHub."}
        parts, used, _ = plan(beat, DEFAULTS)
        self.assertEqual(used, ["OpenAI","APIs","CLI","CSS","npm","GitHub"])
        self.assertIn("sˈi ˈɛl ˈaɪ", str(parts))
        self.assertTrue(beat["say"].startswith("OpenAI"))
        (self.root / "pronunciation.json").write_text('{"SQL":"sequel","AI":null}')
        rules = dictionary(self.root)
        self.assertNotIn("AI", rules)
        self.assertEqual(synthesis(plan({"say":"SQL"}, rules)[0],None), ("sequel",None))
        self.assertEqual(plan({"say":"CLI","spoken":"command line"},rules)[1], [])
        self.assertEqual(synthesis(plan({"say":"a","ipa":"ˈeɪ"},rules)[0],None)[1],"ˈeɪ")
        self.assertTrue(plan({"say":"Test --help"},rules)[2])

    def test_brand(self):
        source = self.root / "demo.png"
        Image.new("RGBA", (512, 384), "red").save(source)
        args = ["assets.py",str(self.root),"demo","--subject","Demo"]
        with self.assertRaises(ValueError):
            assets.validate_brand(self.root, {"brand":"Demo"})
        with patch.object(sys, "argv", args + ["--source",str(source)]):
            assets.main()
        with patch.object(sys, "argv", args + ["--use","mark","--terms","Test fixture"]):
            assets.main()
        cfg = json.loads((self.root/"studio.json").read_text())
        assets.validate_brand(self.root, cfg)
        (self.root/"assets/demo.png").write_bytes(b"changed")
        with self.assertRaises(ValueError):
            assets.validate_brand(self.root, cfg)

    def test_artwork_download(self):
        from unittest.mock import MagicMock
        stream = io.BytesIO(b"abc")
        opener = MagicMock()
        opener.open.return_value = stream
        with patch.object(assets, "public") as check, patch.object(
                assets.urllib.request, "build_opener", return_value=opener):
            source = "https://example.org/icon.png"
            self.assertEqual(assets.fetch(source), b"abc")
            check.assert_called_once_with(source)
            opener.open.assert_called_once_with(source, timeout=20)

    def test_layouts(self):
        from produce import read, validate
        root = Path(__file__).resolve().parents[1] / "framelilt/examples/pixels"
        book = read(root / "story.json")
        cfg = read(root / "studio.json")
        validate(root, book, cfg)
        book[1]["caption"] = "THIS IS MUCH TOO LONG FOR THE AVAILABLE SPACE"
        book[2]["nodes"] = []
        book[3]["highlight"] = 20
        with self.assertRaises(ValueError) as errors:
            validate(root, book, cfg)
        for beat in (2, 3, 4):
            self.assertIn(f"Beat {beat}:", str(errors.exception))

    def test_invalid_assets(self):
        with self.assertRaises(ValueError):
            assets.convert(b"<html/>")
        with self.assertRaises(ValueError):
            assets.convert(b'<svg><image href="file:///tmp/image"/></svg>')
        with self.assertRaises(ValueError):
            assets.public("https://127.0.0.1/logo")
        file = io.BytesIO()
        Image.new("RGBA",(500,500)).save(file,"PNG")
        with self.assertRaises(ValueError):
            assets.convert(file.getvalue())

    @unittest.skipUnless(shutil.which("rsvg-convert"), "optional librsvg")
    def test_svg(self):
        svg = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><title>Demo</title><path d="M0 0H24V24H0Z"/></svg>'
        self.assertEqual(assets.convert(svg, "Demo").width, 1600)
        with self.assertRaises(ValueError):
            assets.convert(svg, "Different")


if __name__ == "__main__":
    unittest.main()
