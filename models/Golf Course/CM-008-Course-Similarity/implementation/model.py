# Reference calculation for F286; not the complete model.
import math
def calculate(v):
    a,b,w,t=v
    if not len(a)==len(b)==len(w) or not a or not all(map(math.isfinite,a+b+w+[t])) or min(w)<0 or sum(w)<=0 or t<=0: raise ValueError('Invalid fingerprint')
    d2=sum(k*(x-y)**2 for x,y,k in zip(a,b,w))/sum(w)
    return 100*math.exp(-d2/(2*t*t))
