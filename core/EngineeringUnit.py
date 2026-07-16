import sympy as sp
import sympy.physics.units as units
from sympy.physics.units import Quantity
from sympy.physics.units.util import convert_to

UNIT_DEF = {}

def get_unit(expr):
    """
    Extract unit portion of an expression.
    """
    magnitude = expr
    for u in expr.atoms(Quantity):
        magnitude = magnitude.subs(u, 1)

    return sp.simplify(expr / magnitude)

def unit_expression_consistancy(expr):
    """
    Verify that all additions/subtractions have matching units.
    """
    if isinstance(expr, sp.Add):
        terms = expr.args
        term_units = [get_unit(term) for term in terms]

        # All units must match
        if not all(u == term_units[0] for u in term_units):
            raise ValueError(
                f"Unit mismatch in addition:\n{term_units}\nConsider Simplifying Expression"
            )

    # Recursively check children
    for arg in expr.args:
        if arg.args:
            unit_expression_consistancy(arg)

    return True

class UnitDefinition:
    def __init__(self, unit, name = None, description = None, category = None, add_to_global = True):
        self.name = name
        if isinstance(unit,sp.Expr) and unit_expression_consistancy(unit):
            self.unit = get_unit(unit)
        else:
            raise ValueError(f"Input of {unit} is not a sp.Quantity entity ")
        self.description = description
        self.category = category

        if add_to_global:
            if not self.name is None:
                UNIT_DEF[self.name] = self
            else:
                raise ValueError("Unit Name not set")

    def confirm_expression(self, expression):
        if isinstance(expression, (list, tuple)):
            return all(self.confirm_expression(item) for item in expression)

        if isinstance(expression, sp.MatrixBase):
            return all(self.confirm_expression(element) for element in expression)

        expression = sp.sympify(expression)


        substitutions = {}

        for sym in expression.atoms(sp.Function):
            if hasattr(sym, "get_unit"):
                substitutions[sym] = sym.get_unit
                
        for sym in expression.free_symbols:
            if hasattr(sym, "get_unit"):
                substitutions[sym] = sym.get_unit
        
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
        if not self.name is None:
            name_check = self.name == other.name
        else:
            name_check = True
        return name_check and self.confirm_expression(other.unit)

    def __hash__(self):
        # Assuming name is unique; include unit for robustness
        return hash((self.name, self.unit))
    

UnitDefinition(units.ampere, "Current", "Electrical  Current", "electrical")
UnitDefinition(units.volt, "Voltage", "Potential Difference", "electrical")
UnitDefinition(units.ohm, "Resistance", "Electrical Resistance", "electrical")
UnitDefinition(units.watt, "Power", "Power", "general")
UnitDefinition(units.coulomb, "Charge", "Electrical Charge", "electrical")
UnitDefinition(units.second, "Time", "Time", "general")
