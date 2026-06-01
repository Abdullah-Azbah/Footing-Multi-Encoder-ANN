import math
from ansys.mapdl.core import Mapdl


class GeneralMaterial:
    def __init__(self, name, density, modulus_of_elasticity, poissons_ratio):
        self.name = name
        self.density = density
        self.modulus_of_elasticity = modulus_of_elasticity
        self.poissons_ratio = poissons_ratio

    def define_general_material_properties(self, apdl: Mapdl, matid: int):
        apdl.mp("dens", matid, self.density)
        apdl.mp("ex", matid, self.modulus_of_elasticity)
        apdl.mp("nuxy", matid, self.poissons_ratio)


class SoilMaterial(GeneralMaterial):
    def __init__(self, name, density, modulus_of_elasticity, poissons_ratio, friction_angle, cohesion):
        super().__init__(name, density, modulus_of_elasticity, poissons_ratio)
        self.friction_angle = friction_angle
        self.cohesion = cohesion

    def define_drucker_prager_soil(self, apdl: Mapdl, matid):
        sin_phi = math.sin(math.radians(self.friction_angle))
        cos_phi = math.cos(math.radians(self.friction_angle))
        pressure_sensitivity = 2 * sin_phi / (math.sqrt(3) * (3 - sin_phi))
        uniaxial_yield_stress = 6 * self.cohesion * cos_phi / (math.sqrt(3) * (3 - sin_phi))
        uniaxial_yield_stress = max(uniaxial_yield_stress, 1e-3)

        apdl.tb("edp", matid, tbopt="lyfun")
        apdl.tbdata(1, pressure_sensitivity, uniaxial_yield_stress)

        apdl.tb("edp", matid, tbopt="LFPOT")
        apdl.tbdata(1, pressure_sensitivity)


class ConcreteMaterial(GeneralMaterial):
    def __init__(self, density, poissons_ratio, compressive_strength):
        name = f"Concrete ({compressive_strength:02} MPa)"
        modulus_of_elasticity = 4700 * compressive_strength**0.5

        super().__init__(name, density, modulus_of_elasticity, poissons_ratio)
        self.compressive_strength = compressive_strength

    def define_damage_plasticity_concrete(self, apdl: Mapdl, matid: int, m=1600):
        apdl.tb("MPLA", matid, tbopt="DPC")
        apdl.tbdata(
            1,
            self.compressive_strength,
            1.15 * self.compressive_strength,
            0.1 * self.compressive_strength,
            1,
            40000,
            -35,
        )
        apdl.tbdata(7, 2, 0, 2e-5, 3000, 2000)
        apdl.tb("MPLA", matid, tbopt="NLOCAL")
        apdl.tbdata(1, m, 2.5)


class BilinearSteel(GeneralMaterial):
    def __init__(self, name, density, modulus_of_elasticity, poissons_ratio):
        super().__init__(name, density, modulus_of_elasticity, poissons_ratio)

        self.yield_strength = 420
        self.tangent_modulus = 1000

    def define_bilinear_hardening(self, apdl: Mapdl, matid: int):
        apdl.tb("plas", matid, tbopt="biso")
        apdl.tbdata(1, self.yield_strength, self.tangent_modulus)
