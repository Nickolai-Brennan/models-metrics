# Reference calculation for F263; not the complete model.
import math
def calculate(v):
    x,y=v
    if not all(map(math.isfinite,v)): raise ValueError('Invalid gradient')
    return 100*math.hypot(x,y)
