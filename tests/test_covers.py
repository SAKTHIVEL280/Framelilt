import json
from pathlib import Path
import sys
import tempfile
import unittest
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "framelilt/scripts"))
import covers
from produce import validate


class CoverTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        (self.base / 'assets').mkdir()
        Image.new("RGB", (400,300),"purple").save(self.base/'assets/image.png')
        (self.base/'studio.json').write_text('{"credit":"Example"}')
        (self.base/'cover.json').write_text(json.dumps(dict(
            file="image.png", line="Test", punch="motion", design="type")))

    def test_variants(self):
        covers.variants(self.base)
        with Image.open(self.base/'cover.png') as a:
            self.assertEqual(a.size,(1080,1920))
            self.assertEqual(a.tobytes(), covers.poster(self.base,1,"type").tobytes())
        self.assertTrue((self.base/'cover-options.jpg').is_file())

    def test_no_forward_references(self):
        with self.assertRaisesRegex(ValueError, "previous shot"):
            validate(self.base,[dict(stage="replay",shot=1,caption="Hi",seconds=2)],{})

    def test_voice_required_for_waveform(self):
        with self.assertRaisesRegex(ValueError,"waveform needs narration"):
            validate(self.base,[dict(stage="waveform",caption="Hi",seconds=2)],{})

    def test_short_cover(self):
        with self.assertRaisesRegex(ValueError,"at least one second"):
            validate(self.base,[dict(stage="cover",caption="Hi",seconds=.5,frames=15,speech=.5)],{},True)
