# Reference calculation for F297; not the complete model.
import math
def calculate(v):
    r,w=v
    if not r or len(r)!=len(w) or not all(map(math.isfinite,r+w)) or min(w)<0 or sum(w)<=0: raise ValueError('Invalid transfer inputs')
    return sum(a*b for a,b in zip(r,w))/sum(w)
