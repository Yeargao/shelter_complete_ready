"""Optional formal property tests; missing Hypothesis is explicitly reported."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
import cascade_compensation as cascade
try:
    from hypothesis import given, settings, strategies as st
except ImportError:
    class RecoveryPropertiesUnavailable(unittest.TestCase):
        @unittest.skip('Hypothesis dependency unavailable; formal properties not executed')
        def test_hypothesis_required(self): pass
else:
    from itertools import product
    flags=st.sampled_from([None,True,False])
    groups=st.lists(st.lists(st.integers(min_value=0,max_value=4),min_size=1,max_size=4,unique=True),min_size=1,max_size=5)
    class RecoveryProperties(unittest.TestCase):
        @given(st.lists(flags,min_size=5,max_size=5),groups)
        @settings(max_examples=250,derandomize=True,deadline=None)
        def test_three_valued_dnf_matches_all_completions(self,values,rules):
            choices=[(True,False) if x is None else (x,) for x in values]
            outcomes={any(all(v[i] for i in group) for group in rules) for v in product(*choices)}
            expected=next(iter(outcomes)) if len(outcomes)==1 else None
            self.assertEqual(cascade._supported(rules,dict(enumerate(values))),expected)
        @given(st.lists(st.booleans(),min_size=5,max_size=5),groups,st.sets(st.integers(min_value=0,max_value=4)))
        @settings(max_examples=250,derandomize=True,deadline=None)
        def test_removal_cannot_create_support(self,values,rules,removed):
            before=cascade._supported(rules,dict(enumerate(values)))
            after=cascade._supported(rules,{i:(v and i not in removed) for i,v in enumerate(values)})
            self.assertFalse(after and not before)
