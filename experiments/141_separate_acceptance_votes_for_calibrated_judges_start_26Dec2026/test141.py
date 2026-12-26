"""Generated fixtures for the two vote budgets, calibration and deployment."""
import unittest
import run141 as a
import numpy as np


def streams():
    return [np.random.default_rng(seed) for seed in (6, 7, 8)]


class SyntheticReplay(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(543)
        self.q = rng.dirichlet(np.ones(4), size=(240, 5))
        self.counts = rng.multinomial(3, np.full(4, .25), size=240)
        self.groups = np.repeat(np.arange(10), 24)
        self.f = a.m.cv.grid_cdf(self.q)
        self.rows, self.y, self.priority, self.f60, self.f100, _ = a.sample(
            self.groups, self.counts, 5, streams(), 12)
        self.loss = a.m.cv.by_vote(self.f)[self.rows, self.y, :, :, 1]

    def test_partition(self):
        for i, row in enumerate(self.rows):
            self.assertEqual(len(set(row)), 100)
            self.assertTrue(np.all(self.counts[row, self.y[i]] > 0))
            left, right = self.groups[row[:60]], self.groups[row[60:]]
            self.assertTrue(set(left).isdisjoint(right))
            self.assertGreaterEqual(len(set(left)), 5)
            for groups, folds in ((left, self.f60[i]), (self.groups[row], self.f100[i])):
                self.assertEqual(len(set(folds)), 5)
                self.assertEqual(len(set(zip(groups, folds))), len(set(groups)))

    def test_100_matches_original(self):
        codes, keep, _ = a.fit(self.loss, self.y, self.priority, self.f100, 4)
        oof, base, maps, _, _ = a.m.fold_scores(self.f[self.rows], self.y, self.f100)
        choices, active, _, _ = a.m.select(oof, self.y, self.priority, base)
        judges = choices[:, 0]
        np.testing.assert_array_equal(codes, judges*9+maps[np.arange(len(judges)), judges])
        np.testing.assert_array_equal(keep, active[:, 0])
        self.assertEqual(a.m.cv.BUDGET, 100)

    def test_separate_fit_and_acceptance(self):
        codes, _, _ = a.fit(self.loss[:, :60], self.y[:, :60], self.priority, self.f60, 4)
        active, ties = a.acceptance(codes, self.loss[:, 60:], self.y[:, :60], self.y[:, 60:], 4)
        for d in range(len(codes)):
            f = self.f[self.rows[d]]
            target = (self.y[d, :, None] <= np.arange(3))
            losses = ((f-target[:, None, None])**2).mean(-1)
            total = np.zeros(5)
            for fold in range(5):
                masked = self.f60[d] == fold
                for j in range(5):
                    k = losses[:60, j][~masked].sum(0).argmin()
                    total[j] += losses[:60, j, k][masked].sum()
            j = total.argmin()
            k = losses[:60, j].sum(0).argmin()
            self.assertEqual(codes[d], j*9+k)
            base = np.bincount(self.y[d, :60], minlength=4)/60
            cdf = (base*(1-4e-6)+1e-6).cumsum()[:-1]
            difference = np.mean((cdf-target[60:])**2)-losses[60:, j, k].mean()
            self.assertEqual(active[d], difference > 1e-12)
            self.assertEqual(ties[d], abs(difference) <= 1e-12)

    def test_direct_test_loss(self):
        decisions = a.validate(self.q, self.counts, self.groups, streams(), draws=12)
        q = self.q[:41]
        c = self.counts[:41]
        blocks = np.arange(len(c))//5
        report = a.evaluate(q, c, blocks, 2, decisions, np.random.default_rng(44), bootstrap=100)
        codes, active, ref, _ = decisions
        for i, name in enumerate(a.POLICIES):
            direct = []
            for d in range(len(codes)):
                deploy = active[d, i] if i < 2 else i == 3
                j, k = divmod(codes[d, 1 if i == 1 else 0], 9)
                f = self.f[:len(c), j, k] if deploy else np.tile(ref[d].cumsum()[:-1], (len(c), 1))
                direct.append(np.mean([np.average([np.mean((z-(y <= np.arange(3)))**2)
                                                   for y in range(4)], weights=h) for z, h in zip(f, c)]))
            self.assertAlmostEqual(np.mean(direct), report["policies"][name]["loss"]["estimate"], places=12)
        self.assertTrue(all("p_holm" not in row for row in report["target_gain_sp"].values()))

    def test_constant_ties_decline(self):
        q = np.tile([1-1e-6, 1e-6], (240, 2, 1))
        code = np.zeros(4, int)
        draw = np.zeros((4, 100), int)
        loss = np.full((4, 40, 2, 9), (1-q[0, 0, 0])**2)
        keep, ties = a.acceptance(code, loss, draw[:, :60], draw[:, 60:], 2)
        self.assertTrue(ties.all() and not keep.any())


if __name__ == "__main__":
    unittest.main()
