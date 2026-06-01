from collections import namedtuple

ParameterRange = namedtuple("SoilType", ["min", "max"])


class SoilType:
    def __init__(
        self,
        name: str,
        density_range: ParameterRange,
        modulus_of_elasticity_range: ParameterRange,
        poissons_ratio_range: ParameterRange,
        friction_angle_range: ParameterRange,
        cohesion_range: ParameterRange,
    ):
        self.name = name
        self.density_range = density_range
        self.modulus_of_elasticity_range = modulus_of_elasticity_range
        self.poissons_ratio_range = poissons_ratio_range
        self.friction_angle_range = friction_angle_range
        self.cohesion_range = cohesion_range


soil_types = [
    SoilType(
        name="Soft Clay",
        density_range=ParameterRange(15, 17),
        modulus_of_elasticity_range=ParameterRange(5, 15),
        poissons_ratio_range=ParameterRange(0.45, 0.50),
        friction_angle_range=ParameterRange(0, 5),
        cohesion_range=ParameterRange(20, 40),
    ),
    SoilType(
        name="Very Loose Silt",
        density_range=ParameterRange(14, 17),
        modulus_of_elasticity_range=ParameterRange(5, 20),
        poissons_ratio_range=ParameterRange(0.30, 0.40),
        friction_angle_range=ParameterRange(25, 30),
        cohesion_range=ParameterRange(0, 5),
    ),
    SoilType(
        name="Loose Sand",
        density_range=ParameterRange(15, 17),
        modulus_of_elasticity_range=ParameterRange(10, 30),
        poissons_ratio_range=ParameterRange(0.25, 0.35),
        friction_angle_range=ParameterRange(28, 32),
        cohesion_range=ParameterRange(0, 0),
    ),
    SoilType(
        name="Silty Sand",
        density_range=ParameterRange(16, 18),
        modulus_of_elasticity_range=ParameterRange(20, 50),
        poissons_ratio_range=ParameterRange(0.25, 0.35),
        friction_angle_range=ParameterRange(28, 34),
        cohesion_range=ParameterRange(0, 5),
    ),
    SoilType(
        name="Medium Dense Sand",
        density_range=ParameterRange(17, 19),
        modulus_of_elasticity_range=ParameterRange(30, 80),
        poissons_ratio_range=ParameterRange(0.25, 0.35),
        friction_angle_range=ParameterRange(32, 36),
        cohesion_range=ParameterRange(0, 0),
    ),
    SoilType(
        name="Sandy Silt",
        density_range=ParameterRange(16, 18),
        modulus_of_elasticity_range=ParameterRange(20, 50),
        poissons_ratio_range=ParameterRange(0.30, 0.40),
        friction_angle_range=ParameterRange(28, 32),
        cohesion_range=ParameterRange(0, 10),
    ),
    SoilType(
        name="Dense Sand",
        density_range=ParameterRange(18, 20),
        modulus_of_elasticity_range=ParameterRange(80, 150),
        poissons_ratio_range=ParameterRange(0.25, 0.35),
        friction_angle_range=ParameterRange(36, 40),
        cohesion_range=ParameterRange(0, 0),
    ),
    SoilType(
        name="Gravelly Sand",
        density_range=ParameterRange(18, 21),
        modulus_of_elasticity_range=ParameterRange(100, 200),
        poissons_ratio_range=ParameterRange(0.20, 0.30),
        friction_angle_range=ParameterRange(38, 42),
        cohesion_range=ParameterRange(0, 0),
    ),
    SoilType(
        name="Very Dense Gravel",
        density_range=ParameterRange(19, 22),
        modulus_of_elasticity_range=ParameterRange(150, 300),
        poissons_ratio_range=ParameterRange(0.20, 0.30),
        friction_angle_range=ParameterRange(40, 45),
        cohesion_range=ParameterRange(0, 0),
    ),
    SoilType(
        name="Crushed Rock",
        density_range=ParameterRange(20, 24),
        modulus_of_elasticity_range=ParameterRange(300, 1000),
        poissons_ratio_range=ParameterRange(0.20, 0.30),
        friction_angle_range=ParameterRange(45, 55),
        cohesion_range=ParameterRange(0, 0),
    ),
    SoilType(
        name="Stiff Clay",
        density_range=ParameterRange(17, 19),
        modulus_of_elasticity_range=ParameterRange(25, 50),
        poissons_ratio_range=ParameterRange(0.40, 0.48),
        friction_angle_range=ParameterRange(10, 20),
        cohesion_range=ParameterRange(40, 80),
    ),
    SoilType(
        name="Hard Clay",
        density_range=ParameterRange(18, 20),
        modulus_of_elasticity_range=ParameterRange(50, 150),
        poissons_ratio_range=ParameterRange(0.40, 0.48),
        friction_angle_range=ParameterRange(15, 25),
        cohesion_range=ParameterRange(80, 150),
    ),
]
