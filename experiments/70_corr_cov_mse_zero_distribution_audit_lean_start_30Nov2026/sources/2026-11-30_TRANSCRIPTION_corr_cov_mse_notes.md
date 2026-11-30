# Transcription of Brando Miranda’s three handwritten pages on correlation, covariance and MSE

**As of 11-30-2026.** The three photographs below are the sources. The same JPEGs are in the project’s Google Drive folder, `Agent Sync (human-readable)/judges-dont-need-psychometrics-or-corr/`. The adjacent `SHA256SUMS.txt` covers the original JPEGs.

Lines in each block follow the photographed lines. Square brackets in ordinary type describe crossings-out, additions or uncertain readings. Literal square brackets inside formulas are retained. Mathematical symbols are typeset in plain text, with subscripts written after an underscore. X̄ and Ȳ represent the writer’s barred or serifed capital letters where discernible. No meaning for the bars is assumed. Ink descriptions refer to visible colour in the photos.

| Page | Repo filename | Bytes | SHA-256 |
|---|---|---|---|
| ① | `2026-11-30_page1_conjectures_mse_zero_limit.jpg` | `490,188` | `d814a95e0f665f58467c7b4342d203ce6a64df0cb8e36ae33f9626ba414a31f2` |
| ② | `2026-11-30_page2_corr_cov_indep_moments.jpg` | `490,774` | `584cf880ebbcea3d70d6575345393c40c914ef5af583cb5d3ada24d7c441f6ea` |
| ③ | `2026-11-30_page3_conclusion_always_wrong.jpg` | `329,938` | `9e0b46aa6e68a103e07309206e12362084841af4c5e4c1b948c84f0d07a01ccf` |


## Page ① · Conjectures and the zero-error implication

A dark circled 1 is at the upper right. At the upper left two groups of dark, nearly black loops cover earlier writing. The opening text and marginal additions appear teal-blue. The large equation, its braces, the circled reference mark and the lower prose appear dark blue-violet, nearly black in places.

**Opening lines, in teal.** A curved line from just above “work” runs up to `guarantee we “learn” the true dist.` [ending of “guarantee” indistinct]. “Conjectures,” “not,” “finite” and “for each” have underlining.

```text
Conjectures: Assume we are optimizing “MSE” (not Corr or Covariance).
1) since N → ∞ / finite for each [crossed out] ε & delta ∈ N. Minimizing MSE unless exactly
at the limit doesn’t “work”, not even with perfect optimizer. Since
```

[There is a stroke through or immediately beside the first ∞. The slash and the word “finite” are both visible. “delta” is written as a word.]

From `“MSE”_{N<∞, opt}` **two arrows** branch right. Reading around the branches:

```text
upper: “MSE”_{N<∞, opt ≠ opt*} ⇒ we aren’t [inked over] guaranteed to fit true dist
       so “MSE” can’t be zero + opt is imperfect.
       You are fucked!
lower: “MSE”_{N<∞, opt*} ⇒ still fucked cuz “MSE_{N<∞}” ≠ [inked over] “MSE_{N=∞}”,
```

[The star and the last letters of the upper subscript are cramped. On a separate line at the left, `except at the limit.` has “at” double-underlined. A long arrow underneath leads to the “so any” passage.]

```text
so any “MSE”_{N→∞, opt*} wants to be proper / set / learn
                         true dist. Also based on argument
                         on other page, [inked over] optimizing “MSE”
                         is not the same as what we
                         do in practice, optimizing corr (or even
                         covariance)
```

[The middle word in “proper / set / learn” could also read “get.” Under `N→∞` is a tiny joining word [“or”?] and then `N=∞`. The inked-over mark belongs before the upper-right “optimizing,” not to this lower subscript.]

**Middle equation, in dark ink.**

```text
if E_{X̄,Ȳ}[(X̄ − Ȳ)²] = 0 ⇒ p_X̄(·) = p_Ȳ(·).  [circled triangular mark]
```

[Over the left expression are an outer brace labelled “LHS,” and an inner brace labelled “MSE” in quotation marks. The brace over the right expression also says “LHS”. Beneath it, an underbrace leads into `“properness” ≡ [inked over] obtain true distribution.` “true” is underlined. The circled mark resembles a capital A or triangle and recurs on page ②.]

**Lower text, in dark ink.**

```text
If the above is true, then maximizing covariance is enough of an objective. However, the
above only holds when the [inked over; “Expected” inserted above] square error is exactly zero. Roughly meaning that
[inked over] the above holds when [inked over] N = ∞ is “exactly” infinity + perfect optimizer.
However neither is true. So maybe we can think about it 3 steps at a time.
1) N → ∞ (limits), for a finite N, & imperfect optimizer, what does it mean
about “MSE”? & most importantly RHS. Do we get the two distributions are
the same?
2) N = ∞ & imperfect optimizer. This case def. “MSE” ≠ 0. So p_X̄(·) ≠ p_Ȳ(·)?
or at least we can’t conclude p_X̄(·) = p_Ȳ(·) for sure [inked over].
```

[“objective” and “exactly” before “zero” are underlined. “MSE” in quotation marks sits above the line near “error is,” below “is” in the preceding line. “for a finite N” is underlined in teal. Only steps 1 and 2 appear. A long teal connector on the right runs between the upper-right “covariance)” and the bottom-right margin. It crosses the lower prose.]

**Bottom-right margin, in teal.**

```text
PS: but optimizing cov.
is not something we really
do...
```

## Page ② · Standardization, independence and moments

Circled 2 at the upper right. The writing and formula annotations appear dark blue-violet. There is no distinct teal section like that on page ①.

```text
What am trying to figure out with “MSE” thing? I was surprised that [inked over] E_{x,y}[(x−y)²] = 0
means dists are the same. p_x(·) = p_y(·)... Which made me see E_{[inked over] z_x,z_y}[(z_x−z_y)²] = 2(1−Corr)
So it nearly looks like Corr = 0 ⇒ “MSE_z” = 0 ⇒ p_X̄(·) = p_Ȳ(·). But that’s false due
to standardizations. ie X̄/σ_X̄ = z_X̄ = (X̄ − E[X̄])/σ_X̄. So Q: if Covariance instead is
zero, does that mean we should be optimizing covariance? E_{X̄,Ȳ}[(X̄−Ȳ²)] =
[inked over] Var_X̄[X̄] + Var_Ȳ[Ȳ] − 2 Cov[X̄,Ȳ]. Q: if Covariance is zero,
is p_X̄(·) = p_Ȳ(·)? ie [inked over] “totally dependent”? (Since they are the same RV &
same dist.). Cov[X̄,Ȳ] = E_{X̄,Ȳ}[(X̄ − [inked over] E_X̄[X̄])(Ȳ − E_Ȳ[Ȳ])]. [crossed out: “If Cov = 0”]
[crossed out: “then”?] if X̄ ⟂ Ȳ means they don’t covary. E_X̄[X̄] E_Ȳ[Ȳ] = 0 · 0.
So “MSE” = σ²_X̄ + σ²_Ȳ ... if p_X̄(·) = p_Ȳ(·) Cov[X̄,Ȳ] ⇒ Var_X̄[X̄]
∴ MSE′ = 2 var[X̄] − 2 var[X̄] = 0. Weird. So fully indep. & fully
same gives ... MES = 0?! ...
```

[No clear “I” between “am” and “trying.” Beneath the first standardized expectation is a brace labelled `MSE_z`. The quoted label after `Corr = 0` is overwritten and resembles “Mxe…_z”; the block follows the nearby label. The numerator in the first fraction is uncentered; the superscript 2 in the later expectation is *inside* the parentheses, beside Ȳ. A brace beneath the sum of variances points down to `2 var[X̄]`. A line under the mean term in the first factor of the covariance expansion is labelled X̄ [attachment unclear]. Near the independence sign is a small arrow to `p(x)p(y)`. The writer underlines “don’t” and places “different” below an underlined “indep.” The last acronym reads “MES.”]

```text
I guess fundamentally, I think / feel optimizing correlation
(or covariance too), should be wrong. Cov should only
capture limited moments, def not moment n ≥ 3 cuz Cov
is an “order 2” moment. That’s roughly the intuition + some
sort of linearity ... cuz Corr capture some sort of linear patterns,
but due to centering & dividing by [inked over] σ_X̄, affine (scale + offsets)
can’t be detected (which I admit I was surprised / missed ... oops?).
```

[“covariance too” is underlined. `E[X^k]` is inserted over “moments” [superscript small].]

```text
So [circled A-like mark] LHS ⇒ RHS eqn... All this [inked over] discussion made me realize
that even [inked over] optimizing for Covariance[X̄,Ȳ], doesn’t actually
lead to “MSE” = 0, which is what we need for p_Ȳ(·) = p_[Ȳ?](·)
cuz of the terms Var_X̄[X̄] + Var[Ȳ] ...
```

[Both subscripts on that last marginal-law equality look y-like; the second is cramped and could be X̄. Above, the corresponding pair is written distinctly as X̄, Ȳ. The second variance in the final line has no clearly legible subscript.]

## Page ③ · “Always wrong”

Circled 3 at the upper right. The writing appears dark blue-violet. “does,” “always wrong” and the final “wrong” are underlined.

```text
So based on this discussion it does seem optimizing
Correlation & Covariance is always wrong. ie it
“wrong” ≡ never [inked over] guarantees properdness ie. that we
[inked over] obtain the true target / distribution (p_X̄(·) = p_Ȳ(·)).
Even with N → ∞ & perfect optimizer over Cov[X̄,Ȳ],
is “wrong”.
```

[“properdness” is the apparent spelling. A small “ie” is inserted just above the left side of the parenthesized equality. The dot in its first argument is heavily marked.]
