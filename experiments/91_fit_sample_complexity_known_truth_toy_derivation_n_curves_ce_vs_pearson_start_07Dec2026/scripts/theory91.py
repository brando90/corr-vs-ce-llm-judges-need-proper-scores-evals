"""Experiment 91: theoretical constants for the well-specified scenario S1 (CE-fit, no data used).
Prints a_th such that E[excess] ~ a_th / N (CE, nRPS) and a_th / sqrt(N) (TVD), from the Fisher information of the
softmax model at the true parameters (pseudo-inverse: the model has K*4 weights but only (K-1)*4 identifiable).
Usage: python3 theory91.py [OUT_JSON]"""
import json, sys
import numpy as np
from toy91 import K, V, GRID, feats, softmax, truth, RIDGE_C
from math import comb

W = np.zeros((K, 4))
for y in range(K):
    W[y] = [np.log(comb(4, y)), 1.2 * y, 0.0, 0.6 * y]
Phi = feats(GRID)
q = softmax(Phi @ W.T)
assert np.abs(q - truth("S1", GRID)).max() < 1e-9, "S1 is not inside the model class"
G = len(GRID)
Jx = []
for g in range(G):
    Dq = np.diag(q[g]) - np.outer(q[g], q[g])          # dq/dz
    Jx.append(np.kron(Dq, Phi[g][None, :]))             # (K, K*4), index k*4+j
Jx = np.array(Jx)
I = np.zeros((K * 4, K * 4))
for g in range(G):
    Dq = np.diag(q[g]) - np.outer(q[g], q[g])
    I += np.kron(Dq, np.outer(Phi[g], Phi[g]))           # Fisher of the softmax = E_x sum_k ... (Dq is the per-x Fisher in z)
I /= G
Ip = np.linalg.pinv(I)
rank = np.linalg.matrix_rank(I, tol=1e-9)
a_ce = 0.5 * np.trace(Ip @ I)
L = np.tril(np.ones((K, K)))[:-1]                        # cumulative map, (K-1, K)
M = np.zeros_like(I)
for g in range(G):
    Jg = L @ Jx[g]
    M += Jg.T @ Jg
M /= G * (K - 1)
a_nrps = np.trace(Ip @ M)
s = np.sqrt(np.einsum("gki,ij,gkj->gk", Jx, Ip, Jx))     # sd of each q_k error at unit N
a_tvd = 0.5 * np.sqrt(2 / np.pi) * s.sum(axis=1).mean()
# ridge bias (AMENDMENT_01): penalty (c/N)||W||^2 shifts theta by delta = -(2c/N) I^+ w_c, w_c = minimum-norm representative
# (rows centred over y). Extra excess: CE (2 c^2/N^2) w_c' I^+ w_c ; nRPS (4 c^2/N^2) w_c' I^+ M I^+ w_c.
wc = (W - W.mean(axis=0, keepdims=True)).ravel()
beta_ce = 2 * RIDGE_C ** 2 * wc @ Ip @ wc
beta_nrps = 4 * RIDGE_C ** 2 * wc @ Ip @ M @ Ip @ wc
out = dict(rank=int(rank), ridge_c=RIDGE_C, a_ce=float(a_ce), a_nrps=float(a_nrps), a_tvd=float(a_tvd),
           beta_ce=float(beta_ce), beta_nrps=float(beta_nrps))
print(out)
if len(sys.argv) > 1:
    json.dump(out, open(sys.argv[1], "w"), indent=1)
