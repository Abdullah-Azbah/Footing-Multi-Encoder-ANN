import pickle
import numpy as np
from PunchingML import FEMResult


class ResultSet:
    def __init__(
        self,
        footing_lx: float,
        footing_t: float,
        footing_lz: float,
        column_lx: float,
        column_lz: float,
        concrete_fc: float,
        rho_x: float,
        rho_z: float,
        e_x: float,
        e_z: float,
        soil_ex: float,
        soil_nuxy: float,
        results: list[FEMResult],
    ):
        self.footing_lx = footing_lx
        self.footing_t = footing_t
        self.footing_lz = footing_lz
        self.column_lx = column_lx
        self.column_lz = column_lz
        self.concrete_fc = concrete_fc
        self.rho_x = rho_x
        self.rho_z = rho_z
        self.e_x = e_x
        self.e_z = e_z
        self.soil_ex = soil_ex
        self.soil_nuxy = soil_nuxy

        self.results = results

    def save(self, save_path: str):
        with open(save_path, "wb") as o:
            pickle.dump(self, o)

    @staticmethod
    def load(file_path: str) -> "ResultSet":
        with open(file_path, "rb") as i:
            return pickle.load(i)

    def print_case(self):
        s = ""
        s += f"{self.footing_lx=}\n"
        s += f"{self.footing_t=}\n"
        s += f"{self.footing_lz=}\n"

        s += f"{self.column_lx=}\n"
        s += f"{self.column_lz=}\n"

        s += f"{self.soil_material.name=:.03}"
        s += f"{self.soil_material.cohesion=:.03}"
        s += f"{self.soil_material.friction_angle=:.03}"
        s += f"{self.soil_material.modulus_of_elasticity=:.03}"
        s += f"{self.soil_material.poissons_ratio=:.03}"
        s += f"{self.soil_material.density=:.03}"

        s += f"{self.concrete_material.compressive_strength=:.03}"
        s += f"{self.concrete_material.compressive_strength=:.03}"

        s += f"{self.rho_x=:.03}"
        s += f"{self.rho_z=:.03}"

        s += f"{self.e_x=:.03}"
        s += f"{self.e_z=:.03}"

        s += f"{self.results[-1].load=:.03}"

        print(s)
