from core.EngineeringConstant import *
from core.EngineeringTerms import *
from core.EngineeringUnit import *
from core.EngineeringEquation import *
import sympy as sp
import sympy.physics.units as units



class OhmsLaw(EngineeringEquation):
    R = EngineeringVariable("R", "Resistance")
    I = EngineeringVariable("I", "Current")
    V = EngineeringVariable("V", "Voltage")

    name = "Ohm's Law"
    lhs = V
    rhs = I * R

class ElectricalPowerLaw(EngineeringEquation):
    P = EngineeringVariable("P", "Power")
    I = EngineeringVariable("I", "Current")
    V = EngineeringVariable("V", "Voltage")

    name = "Electrical Power Law"
    lhs = P
    rhs = I * V

class VoltageSumLaw(EngineeringEquation):
    V_eq = EngineeringVariable("V_eq", "Voltage")
    V = EngineeringVariable("V", "Voltage")

    name = "Voltage Sum Law"
    lhs = V_eq
    rhs = V


class ResistorSeries(EngineeringEquation):
    R_eq = EngineeringVariable("R_eq", "Resistance")
    R = EngineeringVariable("R", "Resistance")

    name = "Series Resistance Law"
    lhs = R_eq
    rhs = R

class ResistorParallel(EngineeringEquation):
    R_eq = EngineeringVariable("R_eq", "Resistance")
    R = EngineeringVariable("R", "Resistance")
    name = "Parallel Resistance Law"
    lhs = 1 / R_eq
    rhs = 1 / R

class CurrentDefinition(EngineeringEquation):
    I = EngineeringVariable("I", "Current")
    t = EngineeringVariable("t", "Time")
    Q = EngineeringFunction("Q", "Charge")(t)

    name = "Current Definition"
    lhs = I
    rhs = sp.Derivative(Q,t)

    
def test_functions():

    print(f"Test Case ohm = {UNIT_DEF["Resistance"].confirm_expression(units.ohms)}---------------------------------------")
    print(f"Test Case 5ohm = {UNIT_DEF["Resistance"].confirm_expression(5*units.ohms)}---------------------------------------")
    print(f"Test Case 5ohm*m = {UNIT_DEF["Resistance"].confirm_expression(5*units.ohms*units.meter)}---------------------------------------")
    print(f"Test Case 5m = {UNIT_DEF["Resistance"].confirm_expression(5*units.meter)}---------------------------------------")
    print(f"Test Case 5 = {UNIT_DEF["Resistance"].confirm_expression(5)}---------------------------------------")
    print(f"Test Case time (h=s?) = {UNIT_DEF["Time"].confirm_expression(5*units.second)}---------------------------------------")

    print()

    ohms_law = OhmsLaw()
    print(ohms_law)
    print(ohms_law.substitute(R= 5*units.ohm))
    V = ohms_law.solve("V")
    power = ElectricalPowerLaw()
    print(power.substitute(V=V))
    I = power.solve("I")[1]
    print("I =",I)
    

    curr_def = CurrentDefinition()
    curr_def.substitute(I=I)
    Q = curr_def.solve("Q")
    print("Q =",Q)
    Q = Q.subs({EngineeringVariable("P","Power"):2*units.watt})
    print(Q)
    

if __name__ == "__main__":
    test_functions()