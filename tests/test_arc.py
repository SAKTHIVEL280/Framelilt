from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]/"framelilt"
sys.path.insert(0,str(ROOT/"scripts"))
import studio, layouts, produce


class ArcTest(unittest.TestCase):
    def setUp(self):
        self.base=ROOT/"examples/object-cut"
        self.b=dict(stage="arc",file="frame.png",caption="Watch the *bounce*",
                    contacts=[.3,.9,1.5],seconds=2,frames=60,speech=1.6)

    def test_motion(self):
        times=self.b["contacts"]
        for t,x in zip(times,[210,540,870]):
            self.assertEqual(layouts.arc_pose(times,t),(x,0))
        self.assertAlmostEqual(layouts.arc_pose(times,.6)[1],324)
        self.assertEqual(layouts.arc_pose([0,.5],0),(210,0))
        produce.validate(self.base,[self.b],{},True)
        frame=studio.stage_frame(self.b,self.base,studio.typography(self.b),.9)
        self.assertEqual(frame.size,(1080,1920))

    def test_contact_validation(self):
        for times in [[],[.1],[.4,.3],[0,.1],[.5,1.95]]:
            with self.assertRaises(ValueError):
                produce.validate(self.base,[dict(self.b,contacts=times)],{},True)
