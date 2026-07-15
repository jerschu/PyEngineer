import sympy as sp
import sympy.physics.units as units

class EngineeringConstant(sp.Symbol):

    def __new__(cls, symbol, value, name, description="", category=""):

        obj = sp.Symbol.__new__(cls, symbol)

        obj.value = value
        obj.name_long = name
        obj.description = description
        obj.category = category

        return obj

    def __repr__(self):
        return self.name
    
    def get_unit(self):
        return self.value
    
g = EngineeringConstant("g",9.80665 * units.meter / units.second**2,"Gravity","Standard acceleration due to gravity","mechanics")