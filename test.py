import sympy as sp
from core.EngineeringTerms import *

x = EngineeringVariable("x",units.meter)
print(x)
f = EngineeringFunction("f",units.meter)(x)
f.definition
print(f)
print(f.definition)