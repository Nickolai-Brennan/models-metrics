# Partial reference calculation.
import math
def calculate(v):
    if len(v)!=5 or not all(math.isfinite(x) and 0<=x<=100 for x in v): raise ValueError('Five bounded components required')
    return sum(x*w for x,w in zip(v,[.15,.30,.20,.25,.10]))
