"""Small regression cases for the hindsight calculations. No price caches required."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.extended_scorecard import compare, downside, ranks, spearman, unconditional
from tools.extended_labels import held


class ScorecardTests(unittest.TestCase):
    def test_equal_values_share_rank(self):
        inf = float('inf')
        self.assertEqual(ranks([inf, -1, 0, inf]), [3.5, 1, 2, 3.5])
        self.assertAlmostEqual(spearman([1, 1, 2], [4, 4, 3]), -1.)
        self.assertIsNone(spearman([4, 4], [3, 5]))

    def test_boundaries_and_same_verdict(self):
        self.assertTrue(held('CHEAP', 32.2, -15.))
        self.assertFalse(held('RICH', 32.2, -15.))
        self.assertTrue(held('FAIR', 32.2, -15.))
        self.assertFalse(held('RICH', 0., 0.))
        sample = [
            dict(day='a', state='CHEAP', hit=True, tr=32.2, excess=-15.),
            dict(day='b', state='FAIR', hit=False, tr=-10., excess=-25.),
            dict(day='c', state='RICH', hit=True, tr=5., excess=-4.),
        ]
        states = dict(a='FAIR', b='RICH', c='CHEAP')
        self.assertEqual(compare('x', sample, states), ['x', 3, 2, 2, 3, 1, 1, '0'])
        self.assertEqual(unconditional('x', sample), ['x', 3, 2, 1, 2, 2])

    def test_lower_downside_changes_both_labels(self):
        entry = dict(price=84.10, prices=dict(BEAR=34.22, BASE=10.37, BULL=122.10, XBULL=138.01),
                     state='FAIR', tier='WATCHLIST', ratio=1.31, metrics=dict(
                         epp_gap_pct=38.3, adj_gap=-.37, cons_return_2yr=-4.9,
                         valuation='MODESTLY OVERVALUED'))
        n, states, moves = downside({'example': entry})
        self.assertEqual((n, states['example']), (1, 'RICH'))
        self.assertEqual(moves[0][1:5], ['1.31', '1.94', 'WATCHLIST', 'AVOID'])
        self.assertEqual(entry['state'], 'FAIR')


if __name__ == '__main__':
    unittest.main()
