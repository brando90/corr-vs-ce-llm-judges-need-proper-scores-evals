# Transcription of Brando's handwritten notes (3 pages, Nov 30 2026)

Transcribed by reading the photos. `[?]` marks uncertain words; `[struck]` marks crossed-out text. Math is transcribed as written (including the steps the analysis flags as wrong).

## Page 1

[struck scribbles at top]

Conjecture: Assume we are optimizing "MSE" (not Corr or Covariance) [annotation: "guarantee we 'learn' the true dist."].

1) Since $N \to \infty$ / finite for each $\epsilon$ & delta & $N$. Minimizing MSE unless exactly at the limit doesn't "work", not even with perfect optimizer. Some
"MSE"$_{N<\infty,\text{opt}}$ -> "MSE"$_{N<\infty,\text{opt}\neq\text{perfect}}$ => we aren't guaranteed to fit true dist so "MSE" can't be zero + opt is imperfect.
-> "MSE"$_{N=\infty,\text{opt}}$ => still fucked cuz "MSE"$_{N<\infty} \neq$ "MSE"$_{N=\infty}$. You are fucked! except at the limit.
-> so only "MSE"$_{N=\infty,\text{opt}}$ works to be proper/[?]/learn true dist. Also based on argument on other page, optimizing "MSE" (A) is not the same as what we do in practice, optimizing corr (or even covariance).

LHS ("MSE") / RHS ("properness"):

$$\text{if } \mathbb{E}_{X,Y}[(X-Y)^{2}] = 0 \Rightarrow p_X(\cdot) = p_Y(\cdot). \quad (A)$$

"properness" := obtain true distribution.

If the above is true, then minimizing expected covariance [?] "MSE" is enough of an objective. However the above only holds when the expected square error is exactly zero. Roughly meaning that the above holds when $N=\infty$ is "exactly" infinity + perfect optimizer. However neither is true. So maybe we can think about it 3 steps at a time.

1) $N \to \infty$ (limits), for a finite $N$, & imperfect optimizer, what does it mean about "MSE"? & most importantly RHS. Do we get the two distributions as the same?

2) $N=\infty$ & imperfect optimizer. This case def. "MSE" $\neq 0$. So $p_X(\cdot) \neq p_Y(\cdot)$? or at least we can't conclude $p_X(\cdot) = p_Y(\cdot)$ for sure.

PS: but optimizing cov. is not something we really do...

## Page 2

What am trying to figure out with "MSE" thing? I was surprised that $\mathbb{E}_{X,Y}[(X-Y)^{2}] = 0$ means dists are the same, $p_X(\cdot)=p_Y(\cdot)$... which made me see $\mathbb{E}_{Z_X,Z_Y}[(Z_X-Z_Y)^{2}] = 2(1-\text{corr})$ ["MSE$_Z$"]. So it nearly looks like Corr $=0 \Rightarrow$ "MSE$_Z$" $=0 \Rightarrow p_X(\cdot)=p_Y(\cdot)$. But that's false due to standardization, i.e. $Z_X = (X - \mathbb{E}[X])/\sigma_X$. So Q: if Covariance instead is zero, does that mean we should be optimizing covariance?

$$\mathbb{E}_{X,Y}[(X-Y)^{2}] = \mathrm{Var}_X[X] + \mathrm{Var}_Y[Y] - 2\,\mathrm{Cov}[X,Y].$$

Q: if Covariance is zero, is $p_X(\cdot)=p_Y(\cdot)$? i.e. "totally dependent"? (since they are the same RV & same dist.)

$\mathrm{Cov}[X,Y] = \mathbb{E}_{X,Y}[(X-\mathbb{E}_X[X])(Y-\mathbb{E}_Y[Y])]$ [annotation: $p(x)p(y)$]. If $X \perp Y$ means they don't covary: $\mathbb{E}_X[\bar X]\,\mathbb{E}_Y[\bar Y] = 0 \cdot 0$.

So "MSE" $= \sigma_X^{2} + \sigma_Y^{2}$... if $p_X(\cdot)=p_Y(\cdot)$, $\mathrm{Cov}[X,Y] \Rightarrow \mathrm{Var}[X]$. $\therefore$ MSE' $= 2\mathrm{Var}[X] - 2\mathrm{Var}[X] = 0$. Weird. So fully indep & fully different [?]/same games... MSE $=0$?! ..

I guess fundamentally, I think/feel optimizing correlation (or covariance too), should be wrong. Cov should only capture limited moments, def not moment $n \geq 3$ [$\mathbb{E}[X^{4}]$] cuz Cov is an "order 2" moment. That's roughly the intuition + some sort of linearity... cuz Corr captures some sort of linear patterns, but due to centering & dividing by $\sigma_X$, affine (scale + offsets) can't be detected (which I admit I was surprised/missed... oops?).

So (A) LHS => RHS eqn... All this discussion made me realize that even optimizing for Covariance$[X,Y]$ doesn't actually lead to "MSE" $=0$, which is what we need for $p_X(\cdot)=p_Y(\cdot)$ cuz of the terms $\mathrm{Var}[X] + \mathrm{Var}[Y]$...

## Page 3

So based on this discussion it does seem optimizing Correlation & Covariance is always wrong. i.e. it "wrong" $\equiv$ never guarantees properness i.e. that we obtain the true target/distribution ($p_X(\cdot)=p_Y(\cdot)$). Even with $N \to \infty$ & perfect optimizer over $\mathrm{Cov}[X,Y]$, is "wrong"?
