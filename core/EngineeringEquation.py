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

        obj.compute_unknowns()

        # Unit verification
        if obj.unknowns:
            variable = obj.unknowns[0]
            try:
                solution = sp.solve(obj.lhs - obj.rhs, variable)[0]
            except IndexError:
                solution = None
            if solution is not None:
                if not variable.definition.confirm_expression(solution):
                    raise TypeError(f"{obj.name}: units are not consistent")
        return obj
           
    def compute_unknowns(self):
        self.variables = [
            x for x in self.free_symbols
            if isinstance(x, EngineeringVariable)
        ]

        self.functions = [
            f for f in self.atoms(sp.Function) 
            if isinstance(f, EngineeringFunction)
        ]

        self.unknowns = self.variables + self.functions

        self.constants = [
            x for x in self.free_symbols
            if isinstance(x, EngineeringConstant)
        ]


    def substitute(self, **kwargs):
        var_by_id = {var.symbol_id: var for var in self.unknowns}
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
        self.compute_unknowns()
        return self
                
    def solve(self, solve_for=""):
        var_by_id = {v.symbol_id: v for v in self.unknowns}

        var = var_by_id.get(solve_for)
        if var is None:
            raise ValueError(f"variable {var} not in {self.name} - {self}")
        else:
            if self.has(sp.Derivative) or self.has(sp.Integral):
                self = sp.dsolve(self, var)
            sol = sp.solve(self,var)

            for i in range(len(sol)):
                sol[i] = convert_to(sol[i],var.get_unit)
            if len(sol) == 1:
                return convert_to(sol[0],var.get_unit)
            elif len(sol) == 0  or sol is None:
                raise ValueError(f"{self.name} cannot be solved in respect to {var}")
            else:
                return sol