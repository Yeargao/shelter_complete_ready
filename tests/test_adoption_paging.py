import sys
from pathlib import Path
import unittest
from unittest.mock import Mock
from pydantic import ValidationError
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from adoption_paging import BrowsePage,present_ranked

class AdoptionPagingTests(unittest.TestCase):
    def rows(self):
        # Synthetic already-ranked sequence, including a match after page one.
        return {'candidate_count':35,'recommendations':[{'animal_id':i,'visual_score':1-i/100,'predicted_adoption_speed':i%5,'health':'healthy' if i%2 else 'injured','dewormed':'yes' if i>=20 else 'no'} for i in range(1,36)]}
    def test_only_page_photos(self):
        result=self.rows(); photo=Mock(side_effect=lambda i: f'preview-{i}')
        present_ranked(result,BrowsePage(offset=12),photo)
        self.assertEqual([r['animal_id'] for r in result['recommendations']],list(range(13,25)))
        self.assertEqual(photo.call_count,12)
        self.assertEqual(result['page'],{'offset':12,'limit':12,'total':35})
        self.assertEqual(result['candidate_count'],35)
    def test_filter_full_catalog_before_page_preserve_scores(self):
        result=self.rows();photo=Mock(return_value=None)
        present_ranked(result,BrowsePage(limit=3,display_filters={'health':'healthy','dewormed':'yes'}),photo)
        self.assertEqual([r['animal_id'] for r in result['recommendations']],[21,23,25])
        self.assertEqual([r['rank'] for r in result['recommendations']],[21,23,25])
        self.assertEqual([r['predicted_adoption_speed'] for r in result['recommendations']],[1,3,0])
        self.assertEqual(result['page']['total'],8)
        self.assertEqual(photo.call_count,3)
    def test_legacy(self):
        result=self.rows();photo=Mock(return_value='preview');present_ranked(result,None,photo)
        self.assertNotIn('page',result);self.assertEqual(len(result['recommendations']),35)
        self.assertEqual(photo.call_count,35)
    def test_empty(self):
        result={'recommendations':[]};photo=Mock();present_ranked(result,BrowsePage(offset=99),photo)
        self.assertEqual(result['page'],{'offset':0,'limit':12,'total':0});photo.assert_not_called()
    def test_last_page_after_catalog_change(self):
        result=self.rows();photo=Mock(return_value=None);present_ranked(result,BrowsePage(offset=1000),photo)
        self.assertEqual(result['page']['offset'],24);self.assertEqual(photo.call_count,11)
    def test_valid_partial_offset(self):
        result=self.rows();present_ranked(result,BrowsePage(offset=34),lambda _:None)
        self.assertEqual(result['page']['offset'],34);self.assertEqual([r['animal_id'] for r in result['recommendations']],[35])
    def test_invalid_page(self):
        for args in [{'offset':-1},{'offset':True},{'limit':0},{'limit':25},{'limit':'12'},{'display_filters':{'health':'injured'}},{'display_filters':{'unexpected':True}}]:
            with self.subTest(args=args), self.assertRaises(ValidationError):BrowsePage(**args)
    def test_reconstruct_global_order(self):
        result=self.rows();expected=[r['animal_id'] for r in result['recommendations']];actual=[]
        for offset in [0,12,24]:
            result=self.rows();present_ranked(result,BrowsePage(offset=offset),lambda _:None)
            actual.extend(r['animal_id'] for r in result['recommendations'])
        self.assertEqual(actual,expected)

if __name__=='__main__':unittest.main()
