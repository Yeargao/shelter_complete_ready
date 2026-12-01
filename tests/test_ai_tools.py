import sys
import unittest
from io import BytesIO
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
import ai_tools

class AIToolsTests(unittest.TestCase):
    def test_image_signature_identical(self):
        from PIL import Image
        def raw(color):
            b=BytesIO();Image.new('RGB',(30,30),color).save(b,format='PNG');return b.getvalue()
        a=ai_tools.image_signature(raw('red'))
        b=ai_tools.image_signature(raw('blue'))
        self.assertAlmostEqual(ai_tools.visual_score(a,a),1)
        self.assertLess(ai_tools.visual_score(a,b),1)

if __name__=='__main__':
    unittest.main()
