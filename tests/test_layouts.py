from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]/"framelilt"
sys.path.insert(0,str(ROOT/"scripts"))
import camera
from produce import validate,read


class LayoutTest(unittest.TestCase):
    def setUp(self):
        self.book=read(ROOT/"examples/layouts.json")
        self.base=ROOT/"examples/pixels"
        for b in self.book:
            b.update(frames=round(30*b["seconds"]),speech=b["seconds"])

    def test_stages(self):
        validate(self.base,self.book,{},True)

    def test_reject_invalid(self):
        for beat,field,value in [(0,"icons",[]),(1,"files",["lake.png"]),
                                 (2,"times",[.8,.3,.1]),(2,"times",[.1,.2,2.98]),
                                 (1,"caption_keys",[[0,540,1],[2.8,510,1]]),
                                 (0,"depart",-3000)]:
            self.setUp()
            self.book[beat][field]=value
            with self.assertRaises(ValueError):
                validate(self.base,self.book,{},True)

    def test_caption_position(self):
        b=self.book[1]
        self.assertEqual(camera.words_pose(b,0,1300,1), [525,.84])
        self.assertEqual(camera.words_pose(b,3,1300,1), [430,1.03])
