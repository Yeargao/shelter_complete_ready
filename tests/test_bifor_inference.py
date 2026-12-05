import hashlib
from io import BytesIO
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import math
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))
import bifor_inference as b
from PIL import Image
import torch


def crop(mode='RGB', size=(48,64), fmt='PNG'):
    out=BytesIO(); Image.new(mode,size).save(out,format=fmt);return b.VerifiedCrop(out.getvalue(),1)

class TestInference(unittest.TestCase):
    def test_preprocess(self):
        t=b.build_transform()(b.decode_crop(crop()))
        self.assertEqual(tuple(t.shape),(3,224,224))
        self.assertAlmostEqual(float(t[0,0,0]),-0.485/0.229,places=5)

    def test_bad_crops(self):
        for c in (b.VerifiedCrop(b'bad',1),b.VerifiedCrop(crop().content,0),crop('L'),crop(size=(8,8)),crop(fmt='BMP')):
            with self.subTest(c=c),self.assertRaises((ValueError,OSError)):
                b.decode_crop(c)

    def test_pinned_load(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'test.pth';torch.save({'state_dict':{'x':torch.ones(2)}},p)
            h=hashlib.sha256(p.read_bytes()).hexdigest()
            self.assertTrue(torch.equal(b.load_checkpoint(p,h)['x'],torch.ones(2)))
            for bad in ('', '0'*64):
                with self.assertRaises(ValueError):b.load_checkpoint(p,bad)

    def test_flip_sum_and_normalize(self):
        class Fixture(torch.nn.Module):
            def forward(self,x):
                y=torch.zeros((len(x),768));y[:,0]=x[:,0,0,0];y[:,1]=x[:,0,0,-1]*2;return y
        def transform(_):
            x=torch.zeros((3,224,224));x[0,0,0]=1;x[0,0,-1]=3;return x
        out=b.embedding_batch(Fixture(),transform,[crop()])[0]
        self.assertAlmostEqual(out[0],1/math.sqrt(5))
        self.assertAlmostEqual(out[1],2/math.sqrt(5))
        self.assertAlmostEqual(math.hypot(*out),1)

    def test_bad_shape_and_zero(self):
        for width in (7,768):
            class Fixture(torch.nn.Module):
                def forward(self,x):return torch.zeros((len(x),width))
            with self.assertRaises(ValueError):b.embedding_batch(Fixture(),b.build_transform(),[crop()])
        with self.assertRaises(ValueError):b.embedding_batch(None,None,[])

    def test_strict_checkpoint_rejection(self):
        # Fixture architecture only; never claim official model verification.
        with patch.object(b,'load_checkpoint',return_value={'wrong':torch.ones(1)}), patch.object(b,'build_architecture',return_value=torch.nn.Linear(2,2)):
            with self.assertRaises(RuntimeError):b.BiforInference('unused','0'*64)

if __name__=='__main__':unittest.main()
