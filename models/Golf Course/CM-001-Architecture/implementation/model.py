# Reference calculation for F252; not the complete model.
import math
def calculate(bearings):
    if not bearings or not all(math.isfinite(x) for x in bearings): raise ValueError('Invalid bearings')
    a=[math.radians(x) for x in bearings]
    return 100*(1-math.hypot(sum(map(math.cos,a)),sum(map(math.sin,a)))/len(a))
