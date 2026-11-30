# Experiment 74 results · Coupled error and independent judge samples · 11-30-2026

**As of 11-30-2026.** These are exact population expectations for constructed finite laws. On the label scale $\{0,1,2\}$, the noisy item has human probabilities $(1/2,0,1/2)$ and the deterministic item has $(0,1,0)$. Both have mean $1$. The point forecast puts all mass on label $1$.

| Expected loss and items scored (lower is better) | Truthful forecast | Point forecast |
|---|---:|---:|
| Independent judge–human sample mean squared error, in squared label units, equally weighted over both items | $1$ | $1/2$ |
| Multiclass Brier score, noisy item alone | $1/2$ | $2$ |
| Normalized ranked probability score, noisy item alone | $1/4$ | $1/2$ |

On a separate fair binary item, every label-valued judge distribution ties at mean squared error $1/2$. Allowing the scalar action $1/2$ lowers the minimum to $1/4$.

For a specified coupling, zero mean squared error forces equality on every positive-weight row. At each positive rational scale in the [derivation and theorem map](MSE_Zero_All_Moments_vs_Antiproper_Judge_MSE_11-30-2026.md), two laws share the same positive error but have different third raw moments. Their common error tends to zero as the scale tends to zero. The [reading guide](HOW_TO_READ_RESULTS.md) defines the losses and denominators. The [Lean compiler output](results/lean_compile_output_30Nov2026.txt), [exact numerical checks](results/numerics_output_30Nov2026.txt) and [pytest output](results/pytest_output_30Nov2026.txt) record the verification.
