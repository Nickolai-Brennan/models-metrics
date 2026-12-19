# Reference calculation for F293 Shannon entropy; not the complete model.
import math
def calculate(v):
    if not v or not all(map(math.isfinite,v)) or min(v)<0 or sum(v)<=0: raise ValueError('Invalid counts')
    return -sum((x/sum(v))*math.log2(x/sum(v)) for x in v if x)
