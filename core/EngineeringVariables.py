import sympy as sp
import sympy.physics.units as units
from sympy.physics.units.util import convert_to
from core.EngineeringConstant import *
from core.EngineeringUnit import *

class EngineeringVariable(sp.Symbol):

    def __new__(cls, symbol, definition_id):

        obj = sp.Symbol.__new__(cls, symbol)
        obj.sym_id = symbol
        obj.definition = UNIT_DEF[definition_id]

        return obj
    
    def __eq__(self, other):
        if not isinstance(other, EngineeringVariable):
            return False
        return super().__eq__(other) and self.definition == other.definition

    def __hash__(self):
        # SymPy relies on hash for caching; include definition to avoid collisions
        return hash((super().__hash__(), self.definition))