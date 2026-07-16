import sympy as sp
import sympy.physics.units as units
from  sympy.physics.units import Quantity
from sympy.physics.units.util import convert_to
from core.EngineeringConstant import *
from core.EngineeringUnit import *  
from sympy.core.function import AppliedUndef


class DefinitionMixin:
    # Expects self._raw_definition to exist
    @staticmethod
    def _parse_definition(raw):
        if isinstance(raw, str):
            if raw in UNIT_DEF:
                return UNIT_DEF[raw]
            raise ValueError(f"Unknown unit: {raw}")
        elif isinstance(raw, Quantity):
            return UnitDefinition(raw, add_to_global = False)
        else:
            raise TypeError("definition must be a string or Quantity")
        
    @property
    def definition(self):
        if hasattr(self, '_cached_definition'):
            return self._cached_definition
        raw = getattr(self, '_raw_definition', None)
        if raw is None:
            return None
        processed = self._parse_definition(raw)
        self._cached_definition = processed
        return processed
    
    @property
    def get_unit(self):
        return self.definition.unit
    

    @property
    def symbol_id(self):
        sym_id = getattr(self, '_sym_id', None)
        if sym_id is None:
            raise AttributeError(f"{self.__class__.__name__} instance has no symbol_id set.")
        return sym_id

class EngineeringVariable(sp.Symbol, DefinitionMixin):
    def __new__(cls, symbol, definition):
        obj = super().__new__(cls, symbol)
        obj._sym_id = symbol
        obj._raw_definition = definition
        return obj

class EngineeringFunction(AppliedUndef, DefinitionMixin):
    def __new__(cls, *args):
        if len(args) == 2:
            symbol, definition = args
            new_cls = type(symbol, (cls,), {})
            new_cls._sym_id = symbol
            new_cls._raw_definition = definition
            return new_cls

        # Instance branch
        obj = super().__new__(cls, *args)
        sym_id = getattr(cls, '_sym_id', None)
        if sym_id is None:
            raise ValueError("Cannot create EngineeringFunction instance without a symbol_id. "
                             "Use EngineeringFunction('F', definition) to create a function class first.")
        obj._sym_id = sym_id
        obj._raw_definition = getattr(cls, '_raw_definition', None)
        return obj

    def __call__(self, x):
        new_obj = super().__new__(self.__class__, x)
        new_obj._sym_id = getattr(self, '_sym_id', None)
        new_obj._raw_definition = getattr(self, '_raw_definition', None)  # <- copy raw
        # The cached definition will be recomputed if needed, or we could copy it too
        if hasattr(self, '_cached_definition'):
            new_obj._cached_definition = self._cached_definition
        return new_obj