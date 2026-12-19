# Reference calculation for F276–F280 normalization; not the complete model.
import math
def calculate(v):
    x,*ref=v
    if not ref or not all(map(math.isfinite,v)): raise ValueError('Invalid reference')
    return 100*sum(y<=x for y in ref)/len(ref)
