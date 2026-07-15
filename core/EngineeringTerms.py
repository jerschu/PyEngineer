import sympy as sp
import sympy.physics.units as units
from  sympy.physics.units import Quantity
from sympy.physics.units.util import convert_to
from core.EngineeringConstant import *
from core.EngineeringUnit import *
class EngineeringTerm:
    def __new__(cls, symbol, definition):
        obj = super().__new__(cls, symbol)

        obj.sym_id = symbol

        if isinstance(definition, str):
            try:
                obj.definition = UNIT_DEF[definition]
            except KeyError:
                raise ValueError(
                    f"{definition} is not a defined unit type.\n"
                    "Currently defined units are:\n"
                    + "\n".join(f" - {unit}" for unit in UNIT_DEF.keys())
                )
        elif isinstance(definition, Quantity):
            obj.definition = UnitDefinition()

        else:
            raise TypeError("definition must be a string or Quantity")

        return obj

    def get_unit(self):
        return self.definition.unit
    

class EngineeringVariable(EngineeringTerm, sp.Symbol):
    pass

class EngineeringFunction(EngineeringTerm, sp.Function):
    pass