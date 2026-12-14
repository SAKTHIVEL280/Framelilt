from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1] / 'framelilt'
sys.path.insert(0, str(ROOT / 'scripts'))
import studio
import showcase
import produce


class ShowcaseTest(unittest.TestCase):
    def setUp(self):
        self.b = dict(stage='laptop', caption='one *number*/can change it', seconds=2,
                      speech=2, frames=60, file='lake.png', gap=92)
        self.base = ROOT/'examples/pixels'

    def test_above_and_below(self):
        for above in (True, False):
            self.b['above'] = above
            produce.validate(self.base, [self.b], {}, True)
            words = studio.typography(self.b)
            low, high = showcase.ink_bounds(words)
            y = showcase.anchor((low,high), 780, 510, 92, above)
            gap = 525-(y+high) if above else y+low-1035
            self.assertAlmostEqual(gap, 92)
            self.assertEqual(studio.stage_frame(self.b, self.base, words, .7).size,(1080,1920))

    def test_reject_crowding_or_conflicting_keys(self):
        for changes in [dict(gap=10), dict(center=1400), dict(above=1),
                        dict(caption_keys=[[0,700,1],[1,900,1]])]:
            with self.assertRaises(ValueError):
                produce.validate(self.base, [dict(self.b, **changes)], {}, True)

    def test_track(self):
        from camera import validate_motion
        from PIL import Image
        poses = [[1,0],[.9,-40]]
        validate_motion(dict(track=poses))
        im = Image.new('RGB',(1080,1920),'black')
        self.assertEqual(showcase.track(im,*poses,0).getpixel((0,0)), (0,0,0))
        self.assertEqual(showcase.track(im,*poses,1).getpixel((0,0)), (242,242,242))
        for bad in [[], [[.4,0],[1,0]], [[1,0],[1,400]]]:
            with self.assertRaises(ValueError):
                validate_motion(dict(track=bad))
