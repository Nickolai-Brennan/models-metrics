# Reference calculation for F270; not the complete model.
import math
def calculate(v):
    a,b=v
    if not all(map(math.isfinite,v)) or min(v)<0: raise ValueError('Invalid strokes')
    return a-b
