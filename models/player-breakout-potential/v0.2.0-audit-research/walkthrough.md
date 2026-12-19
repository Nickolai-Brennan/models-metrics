# Worked example (synthetic, not a player prediction)
1. Older anchor SG/round +0.40, recent 12 measured rounds at +1.00 across >=3 events; prior 12+ rounds and >=3 events. Current=(12*1+8*.4)/20=.76. Reference=max(.76,.4)=.76.
2. Four future 4-round events SG/round 1.7, 1.5, 1.6, 1.7. For 90 days: 16 rounds, 4 events, enough. Mean=1.625; gain=.865; half averages 1.6 and 1.65 both above .76; observed breakout=1. If one hot event dominates and a half is below reference, label=0. If coverage is inadequate, label=null.
3. At recent t-90,-60,-30 days values 0,1,2 with equal weights: slope +1 SG/round/30 days. For quadratic y=x², curvature +2 SG/round/(30 days)², provided date/effective-sample minima. A disjoint fixture change=+1, prior variance=.25, SE²≈.667 gives shrunk change .273 (illustrative).
4. Named APP percentile .90, finish percentile .55: gap .35. Prior APP .85 and finish .60: prior gap .25; persistent=1. If under 25 eligible matched peers, output null.
5. Finish anchor .25, recent 4/8=.50. Current=(8*.50+4*.25)/12=.4167. Future 5/7=.7143; event count and round minimum met for 90 days if >=12 rounds. Increase .2976≥.20 -> observed finish breakout=1.
6. Illustrative fitted model logit .40 -> conditional probability .5987. Assessability .75 -> joint observed probability .4490. This is not a trained forecast or a score for any named player.
7. Brier on binary outcome y=1: (.5987-1)^2=.1610. Compare candidates on identical labels and dates with cluster uncertainty.
