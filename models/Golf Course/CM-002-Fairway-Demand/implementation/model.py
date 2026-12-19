# Reference calculation for F257; not the complete model.
import math
def calculate(v):
    a,b,d=v
    if not all(map(math.isfinite,v)) or min(a,b)<0 or d<=0: raise ValueError('Invalid geometry')
    return (b-a)/d
