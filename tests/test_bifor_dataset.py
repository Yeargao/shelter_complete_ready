"""Source archive fixture contracts; no real-model or data acceptance."""
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))
from bifor_dataset import build_manifest, inspect_archive


def photo(n):
    buf = io.BytesIO()
    Image.new('RGB', (40, 40), (n % 256, n // 256, 21)).save(buf, 'PNG')
    return buf.getvalue()


def archive(path, dataset, tracks, gt=None):
    with ZipFile(path, 'w') as z:
        for track, numbers in tracks.items():
            for i, n in enumerate(numbers):
                z.writestr(f'{dataset}/{track}/{i}.png', photo(n))
        if gt is not None:
            z.writestr(f'{dataset}/gt_sibetan.json', json.dumps(gt))
    return path, dataset


class SourceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def test_tracklets_are_not_dogs_and_selection_is_deterministic(self):
        sib = archive(self.root / 's.zip', 'Sibetan', {'0': [1, 2], '1': [3, 4], '2': [5, 6]},
                      {'4': [0, 1], '7': [2]})
        result = build_manifest(sib, partial=True)
        self.assertEqual(result, build_manifest(sib, partial=True))
        self.assertEqual(result['source_audits'][0]['tracklets'], 3)
        self.assertEqual(result['source_audits'][0]['source_identities'], 2)
        self.assertEqual(len(result['records']), 2)
        record = next(r for r in result['records'] if r['source_id'] == 'Sibetan:4')
        self.assertEqual({p['tracklet'] for p in record['photos']}, {'0', '1'})
        self.assertFalse(result['complete'])
        with self.assertRaises(ValueError):
            build_manifest(sib)

    def test_exact_80_prioritizes_sibetan(self):
        sib = archive(self.root / 's.zip', 'Sibetan',
                      {str(i): [2*i+1, 2*i+2] for i in range(59)},
                      {str(i): [i] for i in range(59)})
        yt = archive(self.root / 'y.zip', 'YT-BB-Dog',
                     {f'dog{i}': [200+2*i, 201+2*i] for i in range(30)})
        result = build_manifest(sib, yt)
        self.assertTrue(result['complete'])
        self.assertEqual(len(result['records']), 80)
        self.assertEqual(sum(r['dataset'] == 'Sibetan' for r in result['records']), 59)
        self.assertEqual(len({r['source_id'] for r in result['records']}), 80)
        self.assertTrue(all(len(r['photos']) >= 2 for r in result['records']))

    def test_ground_truth_must_cover_all_tracklets(self):
        sib = archive(self.root / 's.zip', 'Sibetan', {'0': [1, 2], '1': [3, 4]}, {'0': [0]})
        with self.assertRaises(ValueError):
            inspect_archive(*sib, 'Sibetan')

    def test_yt_split_labels_and_test_priority(self):
        yt=archive(self.root/'yt.zip','YT-BB-Dog',{'train/0':[1,2],'test/2000':[3,4]})
        audit,rows=inspect_archive(*yt,'YT-BB-Dog')
        self.assertEqual(audit['source_split_counts'],{'train':1,'test':1})
        self.assertEqual([r['source_id'] for r in rows],['YT-BB-Dog:2000','YT-BB-Dog:0'])
        self.assertEqual(rows[0]['source_split'],'test')
        self.assertEqual(rows[0]['photos'][0]['tracklet'],'test/2000')

    def test_yt_repeated_label_across_splits_is_rejected(self):
        yt=archive(self.root/'yt.zip','YT-BB-Dog',{'train/0':[1,2],'test/0':[3,4]})
        with self.assertRaises(ValueError):inspect_archive(*yt,'YT-BB-Dog')

    def test_cross_identity_hash_collision_is_rejected(self):
        yt = archive(self.root / 'y.zip', 'YT-BB-Dog', {'a': [1, 2], 'b': [1, 3]})
        with self.assertRaises(ValueError):
            inspect_archive(*yt, 'YT-BB-Dog')


if __name__ == '__main__':
    unittest.main()
