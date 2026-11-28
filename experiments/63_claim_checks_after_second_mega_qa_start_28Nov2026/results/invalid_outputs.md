# Experiment 63, part 1: invalid judge outputs per judge and set

Data: the frozen bundle (sha256 55935c4daacdf2ad...); 25 judge-by-set cells. An invalid output is a response that could not be parsed; Experiment 28's frozen rule replaces it by the uniform forecast. Counts are items, shares are of the set's items (lower is better; 0 means every response was parsed).

| Set (items) | GPT-6 Astra | Claude Opus 5.5 | Kimi K3 | GLM 5.3 | DeepSeek V4.1 Flash |
|---|---|---|---|---|---|
| ChaosNLI SNLI (600) | 0 (0.0%) | 15 (2.5%) | 52 (8.7%) | 4 (0.7%) | 15 (2.5%) |
| ChaosNLI MNLI-m (600) | 0 (0.0%) | 7 (1.2%) | 85 (14.2%) | 13 (2.2%) | 51 (8.5%) |
| alphaNLI (400) | 0 (0.0%) | 17 (4.2%) | 8 (2.0%) | 36 (9.0%) | 34 (8.5%) |
| DICES-350 (350) | 0 (0.0%) | 2 (0.6%) | 7 (2.0%) | 0 (0.0%) | 21 (6.0%) |
| DICES-990 (400) | 0 (0.0%) | 0 (0.0%) | 16 (4.0%) | 1 (0.2%) | 18 (4.5%) |

Largest share in any cell: 14.2% (Kimi K3 on ChaosNLI MNLI-m).

DICES-350 mean forecast probability of "unsafe" (percent; the human rate is 32.7%):

| Judge | With the placeholders (the number the paper reports) | Over valid outputs only |
|---|---|---|
| GPT-6 Astra | 13.8 | 13.8 |
| Claude Opus 5.5 | 24.0 | 23.9 |
| Kimi K3 | 12.0 | 11.6 |
| GLM 5.3 | 13.6 | 13.6 |
| DeepSeek V4.1 Flash | 8.6 | 7.0 |
