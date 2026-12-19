# Reference calculation for F281 Pearson; not the complete model.
import math
from statistics import correlation
def calculate(v):
    x,y=v
    if len(x)!=len(y) or len(x)<3 or not all(map(math.isfinite,x+y)): raise ValueError('Invalid pairs')
    return correlation(x,y)
