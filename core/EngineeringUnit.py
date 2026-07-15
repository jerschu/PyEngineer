import sympy as sp
import sympy.physics.units as units
from sympy.physics.units.util import convert_to
from core.EngineeringConstant import *
from core.EngineeringVariables import *


UNIT_DEF = {}

class UnitDefinition:
    def __init__(self, name, unit , description = "", category = ""):
        self.name = name
        self.unit = unit
        self.description = description
        self.category = category

        UNIT_DEF[self.name] = self

    def confirm_expression(self, expression):
        if isinstance(expression, (list, tuple)):
            return all(self.confirm_expression(item) for item in expression)

        if isinstance(expression, sp.MatrixBase):
            return all(self.confirm_expression(element) for element in expression)

        expression = sp.sympify(expression)

        # Substitute variables with their units
        substitutions = {}
        for sym in expression.free_symbols:
            if isinstance(sym, EngineeringVariable):
                substitutions[sym] = sym.definition.unit
            elif isinstance(sym, EngineeringConstant):
                substitutions[sym] = sym.value
        unit_expr = expression.subs(substitutions)
        try:
            converted_expr = convert_to(unit_expr, self.unit)
            if converted_expr == self.unit:
                return True
            return bool(sp.simplify(converted_expr / self.unit).is_number)
        except Exception:
            # Fallback: compare dimensions directly
            try:
                return unit_expr.dimension == self.unit.dimension
            except AttributeError:
                # If expression has no dimension, accept only if variable is dimensionless
                return False
        
    def __eq__(self, other):
        if not isinstance(other, UnitDefinition):
            return False
        return self.name == other.name and self.confirm_expression(other.unit)

    def __hash__(self):
        # Assuming name is unique; include unit for robustness
        return hash((self.name, self.unit))

UnitDefinition("Current", units.ampere, "Electrical  Current", "electrical")
UnitDefinition("Voltage", units.volt, "Potential Difference", "electrical")
UnitDefinition("Resistance", units.ohm, "Electrical Resistance", "electrical")
UnitDefinition("Time", units.second, "Time", "mechanical")