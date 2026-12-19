# Partial reference calculation.
import math
def calculate(v):
    f,m,c=v
    if not all(map(math.isfinite,v)) or not f<=m<=c: raise ValueError('Invalid percentile ordering')
    return c-f
