from pathlib import Path
import sys
import unittest

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"framelilt/scripts"))
import camera


class Camera(unittest.TestCase):
    def test_anchor(self):
        keys = [[0,1,200,650], [.38,1.5,200,650], [1,2,200,650]]
        camera.validate(keys,1)
        for i in range(31):
            x,y,r,b = camera.lens(keys,i/30)
            self.assertAlmostEqual((200-x)*1080/(r-x),200)
            self.assertAlmostEqual((650-y)*1920/(b-y),650)
            self.assertTrue(0<=x<r<=1080 and 0<=y<b<=1920)

    def test_no_op_and_holds(self):
        im = Image.new("RGB",(1080,1920))
        self.assertIs(camera.move(im,{},1),im)
        self.assertIs(camera.transition(im,{"frames":30,"exit_move":True},.1,"white"),im)
        keys = [[.1,1.25,500,500],[.4,2,500,500]]
        self.assertEqual(camera.lens(keys,0),camera.lens(keys,.1))
        self.assertEqual(camera.lens(keys,1),camera.lens(keys,.4))

    def test_reject_invalid(self):
        for k in ([1,1,1000,2000],[1,.8,20,20],[0,1,0,0],[1,2,1],[2,2,100,100]):
            with self.assertRaises(ValueError):
                camera.validate([[0,1,0,0],k],1)
