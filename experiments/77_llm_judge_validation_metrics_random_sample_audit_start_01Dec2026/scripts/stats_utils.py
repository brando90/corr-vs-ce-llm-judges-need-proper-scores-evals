from math import comb, sqrt
def wilson(k, n, z=1.959963984540054):
    if n == 0: return (float('nan'),) * 2
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)
def fisher_greater(a, b, c, d):
    """One-sided Fisher exact p for [[a,b],[c,d]] (row1 = exposed), alternative: row1 rate > row2 rate."""
    r1, c1, n = a + b, a + c, a + b + c + d
    den = comb(n, c1)
    return sum(comb(r1, x) * comb(n - r1, c1 - x) for x in range(a, min(r1, c1) + 1)) / den
def cohen_kappa(x, y):
    n = len(x); cats = sorted(set(x) | set(y))
    po = sum(i == j for i, j in zip(x, y)) / n
    pe = sum((x.count(c) / n) * (y.count(c) / n) for c in cats)
    return float('nan') if pe == 1 else (po - pe) / (1 - pe)
