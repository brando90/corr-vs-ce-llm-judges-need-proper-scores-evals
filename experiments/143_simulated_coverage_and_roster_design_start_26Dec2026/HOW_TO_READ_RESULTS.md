# How to read this simulation, 12-26-2026

**Doc link** [All cases](results.md) · [Inputs and streams](PROTOCOL.md)

**TLDR** This experiment tests an inference procedure. It uses no human ratings or fitted judges. All effects are hypothetical summaries, and no model is selected or trained.

An effect of one point corresponds to one percent of an assumed common reference risk. Positive means a smaller loss from proper-score selection. The simulations directly generate continuous summary differences in points. The two designs are separate. Only the first simulates group bootstrap intervals. The second calibrates interval widths using the assumed population of rosters and tasks, which would be unknown in an actual deployment study.

For example, the six-roster, eight-task rows test the same one-point threshold under two different assumed roster standard deviations. Compare coverage first. A larger discovery probability alongside excessive false positives is a weakness. The intervals in square brackets describe Monte Carlo precision across independent simulated studies, not uncertainty in a measured judge effect. The settings illustrate sensitivity. They are not estimates from the 16-set synthesis and they do not prescribe a sample size.
