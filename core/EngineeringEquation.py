import sympy as sp
import sympy.physics.units as units
from sympy.physics.units.util import convert_to

from core.EngineeringTerms import *
from core.EngineeringTerms import *

class EngineeringEquation(sp.Eq):

    def __new__(cls, lhs=None, rhs=None, **kwargs):
        lhs = cls.lhs if lhs is None else lhs
        rhs = cls.rhs if rhs is None else rhs

        obj = super().__new__(cls, lhs, rhs, **kwargs)
        obj.name = cls.name


        # Verify symbols
        for symbol in obj.free_symbols:
            if not isinstance(
                symbol,
                (EngineeringVariable, EngineeringConstant)
            ):
                raise TypeError(
                    f"{obj.name}: {symbol} is not an engineering symbol"
                )

        obj.variables = [
            x for x in obj.free_symbols
            if isinstance(x, EngineeringVariable)
        ]

        obj.constants = [
            x for x in obj.free_symbols
            if isinstance(x, EngineeringConstant)
        ]

        # Unit verification
        if obj.variables:
            variable = obj.variables[0]
            try:
                solution = sp.solve(obj.lhs - obj.rhs, variable)[0]
            except IndexError:
                solution = None
            if solution is not None:
                if not variable.definition.confirm_expression(solution):
                    raise TypeError(f"{obj.name}: units are not consistent")
        return obj
           

    def substitute(self, **kwargs):
        var_by_id = {var.sym_id: var for var in self.variables}
        for key, value in kwargs.items():
            var = var_by_id.get(key)
            if var is None:
                raise ValueError(f"variable {key} not in {self.name} - {self}")
            else:
                if var.definition.confirm_expression(value):
                    self.lhs = self.lhs.subs({var: value})
                    self.rhs = self.rhs.subs({var: value})
                else:
                    # Debug: show why it failed
                    print(f"confirm_expression returned False for {value}")
                    raise ValueError(f"Units of {value} cannot convert to {var.definition.unit}")
        return self
                
    def solve(self, solve_for=""):
        var_by_id = {v.sym_id: v for v in self.variables}

        var = var_by_id.get(solve_for)
        if var is None:
            raise ValueError(f"variable {var} not in {self.name} - {self}")
        else:
            sol = sp.solve(self,var)
            if len(sol) == 1:
                return sol[0]
            elif len(sol) == 0  or sol is None:
                raise ValueError(f"{self.name} cannot be solved in respect to {var}")
            else:
                return sol