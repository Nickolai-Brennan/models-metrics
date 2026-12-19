# Reference calculation for F274; not the complete model.
import math
def calculate(v):
    speed,toward,bearing=v
    if not all(map(math.isfinite,v)) or speed<0: raise ValueError('Invalid wind')
    return speed*math.cos(math.radians(toward-bearing))
