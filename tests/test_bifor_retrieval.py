"""Synthetic vector contract tests, not real BIFOR accuracy evidence."""
import math
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))
from bifor_retrieval import EmbeddingSpec, DogEmbedding, normalize, retrieve_candidates


class BiforRetrievalTests(unittest.TestCase):
    def setUp(self):
        self.spec = EmbeddingSpec('fixture', 'crop-v1', 2)

    def row(self, animal, image, vector, spec=None):
        return DogEmbedding(animal, image, spec or self.spec, vector)

    def test_normalizes_extreme_values(self):
        for vector in ([3, 4], [1e308, 1e308], [1e-308, 1e-308]):
            self.assertAlmostEqual(math.hypot(*normalize(vector, self.spec)), 1.0)

    def test_invalid_vectors(self):
        for vector in ([0, 0], [1], [math.inf, 1], [math.nan, 1], [True, 1], ['1', 1]):
            with self.subTest(vector=vector), self.assertRaises(ValueError):
                normalize(vector, self.spec)

    def test_top_k_unique_and_stable_tie(self):
        gallery = [self.row(3, 9, [2, 0]), self.row(1, 5, [1, 0]),
                   self.row(1, 2, [1, 0]), self.row(2, 4, [0, 1])]
        result = retrieve_candidates([[1, 0]], gallery, self.spec, top_k=2)
        self.assertEqual([(r.animal_id, r.image_id) for r in result], [(1, 2), (3, 9)])
        self.assertEqual([r.similarity for r in result], [1.0, 1.0])
        self.assertEqual(result, retrieve_candidates([[1, 0]], reversed(gallery), self.spec, top_k=2))

    def test_aggregation_comparison(self):
        gallery = [self.row(1, 1, [1, 0]), self.row(2, 2, [1, 1])]
        query = [[1, 0], [0, 1]]
        self.assertEqual(retrieve_candidates(query, gallery, self.spec)[0].animal_id, 1)
        self.assertEqual(retrieve_candidates(query, gallery, self.spec, aggregation='mean')[0].animal_id, 2)

    def test_unknown_and_empty_gallery_do_not_decide_identity(self):
        self.assertEqual(retrieve_candidates([[1, 0]], [], self.spec), [])
        result = retrieve_candidates([[1, 0]], [self.row(1, 1, [-1, 0])], self.spec)
        self.assertEqual(result[0].similarity, -1.0)
        self.assertFalse(hasattr(result[0], 'same_animal'))

    def test_rejects_version_or_dimension_mismatch(self):
        for spec in (EmbeddingSpec('other', 'crop-v1', 2),
                     EmbeddingSpec('fixture', 'crop-v2', 2),
                     EmbeddingSpec('fixture', 'crop-v1', 3)):
            with self.assertRaises(ValueError):
                retrieve_candidates([[1, 0]], [self.row(1, 1, [1, 0], spec)], self.spec)

    def test_rejects_invalid_gallery_ids(self):
        for gallery in ([self.row(0, 1, [1, 0])], [self.row(1, True, [1, 0])],
                        [self.row(1, 1, [1, 0]), self.row(2, 1, [0, 1])]):
            with self.assertRaises(ValueError):
                retrieve_candidates([[1, 0]], gallery, self.spec)

    def test_rejects_bad_retrieval_parameters(self):
        for kwargs in ({'top_k': 0}, {'top_k': True}, {'aggregation': 'unknown'}):
            with self.assertRaises(ValueError):
                retrieve_candidates([[1, 0]], [], self.spec, **kwargs)
        with self.assertRaises(ValueError):
            retrieve_candidates([], [], self.spec)

    def test_rejects_bad_spec(self):
        for args in (('', 'crop', 2), ('model', '', 2), ('model', 'crop', 0), ('model', 'crop', True)):
            with self.assertRaises(ValueError):
                EmbeddingSpec(*args)


if __name__ == '__main__':
    unittest.main()
