import random
from ansys.mapdl.core import Mapdl
from collections import namedtuple
from PunchingML.materials import ConcreteMaterial
from PunchingML.materials import SoilMaterial
from PunchingML.materials import BilinearSteel
from PunchingML.soil_types import soil_types

apdl_element = namedtuple("element", ["id", "type"])


class Case:
    def __init__(
        self,
        footing_lx: float,
        footing_ly: float,
        footing_lz: float,
        column_lx: float,
        column_lz: float,
        soil_material: SoilMaterial,
        concrete_material: ConcreteMaterial,
        rho_x: float,
        rho_z: float,
        e_x: float,
        e_z: float,
    ):

        self.footing_lx = footing_lx
        self.footing_ly = footing_ly
        self.footing_lz = footing_lz

        self.column_lx = column_lx
        self.column_ly = 1000
        self.column_lz = column_lz

        self.soil_lx = 3 * footing_lx
        self.soil_lz = 3 * footing_lz
        self.soil_ly = max(self.soil_lx, self.soil_lz)

        self.soil_material = soil_material
        self.concrete_material = concrete_material

        self.e_x = e_x
        self.e_z = e_z

        self.rho_x = rho_x
        self.rho_z = rho_z

    def analyze(self, apdl: Mapdl, solve=True):

        # fixed materials
        bilinear_steel = BilinearSteel("Steel NL", 7.85e-6, 200e3, 0.3)

        # material IDs
        soil_matid = 1
        linear_elastic_soil_matid = 2
        damage_plasticity_concrete_matid = 3
        linear_elastic_concrete_matid = 4
        nonlinear_steel_matid = 5

        # real constants
        column_footing_contact_real = 1
        footing_soil_contact_real = 2
        remote_contact_real = 3

        # section IDs
        rebar_secnum = 2
        smeared_reinforcement_secnum_x = 3
        smeared_reinforcement_secnum_z = 4

        # cooridnate systems
        element_csys_id = 12

        # elements
        solid186 = apdl_element(1, "solid186")
        target170 = apdl_element(2, "targe170")
        cpt216 = apdl_element(3, "cpt216")
        mesh200_quad = apdl_element(4, "mesh200")
        contact174_normal = apdl_element(5, "conta174")
        contact174_bonded = apdl_element(6, "conta174")
        contact174_mpc = apdl_element(7, "conta174")
        target170_mpc = apdl_element(8, "targe170")
        mesh200_link = apdl_element(9, "mesh200")

        apdl.run("/nerr,,99999999,0")
        # preprocessing
        apdl.prep7()

        apdl.et(*solid186)

        apdl.et(*contact174_normal)
        apdl.keyopt(contact174_normal.id, 10, 0)
        apdl.keyopt(contact174_normal.id, 12, 1)  # 0=frictionless, 1=rough, 5=bonded (always)

        apdl.et(*target170)

        apdl.et(*contact174_bonded)
        apdl.keyopt(contact174_bonded.id, 12, 5)

        apdl.et(*cpt216)
        apdl.keyopt(cpt216.id, 18, 2)

        apdl.et(*mesh200_quad)
        apdl.keyopt(mesh200_quad.id, 1, 6)

        apdl.et(*contact174_mpc)
        apdl.keyopt(contact174_mpc.id, 12, 5)
        apdl.keyopt(contact174_mpc.id, 4, 1)
        apdl.keyopt(contact174_mpc.id, 2, 2)

        apdl.et(*target170_mpc)
        apdl.keyopt(target170_mpc.id, 2, 1)
        apdl.keyopt(target170_mpc.id, 4, "111111")

        apdl.et(*mesh200_link)
        apdl.keyopt(mesh200_link.id, 1, 2)

        bilinear_steel.define_general_material_properties(apdl, nonlinear_steel_matid)
        bilinear_steel.define_bilinear_hardening(apdl, nonlinear_steel_matid)

        self.soil_material.define_general_material_properties(apdl, linear_elastic_soil_matid)

        self.soil_material.define_general_material_properties(apdl, soil_matid)
        self.soil_material.define_drucker_prager_soil(apdl, soil_matid)

        self.concrete_material.define_general_material_properties(apdl, linear_elastic_concrete_matid)

        self.concrete_material.define_general_material_properties(apdl, damage_plasticity_concrete_matid)
        self.concrete_material.define_damage_plasticity_concrete(apdl, damage_plasticity_concrete_matid)

        apdl.clocal(element_csys_id, 0)

        apdl.sectype(rebar_secnum, "reinf", "disc")
        apdl.secdata(nonlinear_steel_matid, 25**2 / 4 * 3.14, "mesh")

        apdl.sectype(smeared_reinforcement_secnum_x, "reinf", "smear")
        apdl.secdata(nonlinear_steel_matid, self.footing_ly * self.rho_x, 1, element_csys_id, val6="mesh")

        apdl.sectype(smeared_reinforcement_secnum_z, "reinf", "smear")
        apdl.secdata(nonlinear_steel_matid, self.footing_ly * self.rho_z, 1, element_csys_id, 90, val6="mesh")

        apdl.mat(linear_elastic_concrete_matid)

        apdl.block(
            x1=-self.footing_lx / 2,
            x2=self.footing_lx / 2,
            y1=0,
            y2=self.footing_ly,
            z1=-self.footing_lz / 2,
            z2=self.footing_lz / 2,
        )

        apdl.lsel("s", "loc", "y", 0)
        apdl.lsel("a", "loc", "y", self.footing_ly)
        apdl.lesize("all", ndiv=26)
        apdl.lsel("s", "loc", "y", self.footing_ly / 2)
        apdl.lesize("all", ndiv=8)

        apdl.block(
            x1=-self.column_lx / 2,
            x2=self.column_lx / 2,
            y1=self.footing_ly,
            y2=self.footing_ly + self.column_ly,
            z1=-self.column_lz / 2,
            z2=self.column_lz / 2,
        )

        apdl.vsel("s", "loc", "y", self.footing_ly, self.footing_ly + self.column_ly)
        apdl.aslv("s")
        apdl.lsla("s")
        apdl.lsel("u", "loc", "y", self.footing_ly + self.column_ly / 2)
        apdl.lesize("all", ndiv=6)
        apdl.lsel("s", "loc", "y", self.footing_ly + self.column_ly / 2)
        apdl.lesize("all", ndiv=30)

        apdl.type(solid186.id)
        apdl.mshape(0, "3d")
        apdl.mshkey(1)

        apdl.vsel("all")
        apdl.vmesh("all")

        column_rebar_keypoints = []
        k1 = apdl.k(x=self.column_lx / 2 - 40, y=self.footing_ly + self.column_ly, z=self.column_lz / 2 - 40)
        k2 = apdl.k(x=self.column_lx / 2 - 40, y=self.footing_ly - 60, z=self.column_lz / 2 - 40)
        k3 = apdl.k(x=self.footing_lx / 4, y=self.footing_ly - 60, z=self.footing_lz / 4)
        apdl.l(k1, k2)
        apdl.l(k2, k3)
        column_rebar_keypoints += [k1, k2, k3]

        k1 = apdl.k(x=-self.column_lx / 2 + 40, y=self.footing_ly + self.column_ly, z=self.column_lz / 2 - 40)
        k2 = apdl.k(x=-self.column_lx / 2 + 40, y=self.footing_ly - 60, z=self.column_lz / 2 - 40)
        k3 = apdl.k(x=-self.footing_lx / 4, y=self.footing_ly - 60, z=self.footing_lz / 4)
        apdl.l(k1, k2)
        apdl.l(k2, k3)
        column_rebar_keypoints += [k1, k2, k3]

        k1 = apdl.k(x=-self.column_lx / 2 + 40, y=self.footing_ly + self.column_ly, z=-self.column_lz / 2 + 40)
        k2 = apdl.k(x=-self.column_lx / 2 + 40, y=self.footing_ly - 60, z=-self.column_lz / 2 + 40)
        k3 = apdl.k(x=-self.footing_lx / 4, y=self.footing_ly - 60, z=-self.footing_lz / 4)
        apdl.l(k1, k2)
        apdl.l(k2, k3)
        column_rebar_keypoints += [k1, k2, k3]

        k1 = apdl.k(x=self.column_lx / 2 - 40, y=self.footing_ly + self.column_ly, z=-self.column_lz / 2 + 40)
        k2 = apdl.k(x=self.column_lx / 2 - 40, y=self.footing_ly - 60, z=-self.column_lz / 2 + 40)
        k3 = apdl.k(x=self.footing_lx / 4, y=self.footing_ly - 60, z=-self.footing_lz / 4)
        apdl.l(k1, k2)
        apdl.l(k2, k3)
        column_rebar_keypoints += [k1, k2, k3]

        apdl.ksel("none")
        for k in column_rebar_keypoints:
            apdl.ksel("a", "kp", "", k)

        apdl.lslk("s")

        apdl.lesize("all", ndiv=50)
        apdl.type(mesh200_link.id)
        apdl.secnum(rebar_secnum)
        apdl.mat(nonlinear_steel_matid)
        apdl.lmesh("all")

        apdl.ereinf()

        apdl.real(column_footing_contact_real)
        apdl.type(contact174_bonded.id)
        apdl.esel("s", "cent", "y", 0, self.footing_ly)
        apdl.nsle("all")
        apdl.nsel("r", "loc", "y", self.footing_ly)
        apdl.esurf()

        apdl.type(target170.id)
        apdl.esel("s", "ename", "", solid186.type)
        apdl.esel("r", "cent", "y", self.footing_ly, self.footing_ly + self.column_ly)
        apdl.nsle("all")
        apdl.nsel("r", "loc", "y", self.footing_ly)
        apdl.esurf()

        apdl.allsel("all", "all")
        apdl.esel("s", "cent", "y", 0, self.footing_ly)
        apdl.esel("u", "type", "", mesh200_link.id)

        apdl.asel("s", "loc", "y", 0)
        apdl.aoffst("all", -40)
        apdl.asel("u", "loc", "y", 0)
        apdl.lsla("s")
        apdl.mat(nonlinear_steel_matid)
        apdl.type(mesh200_quad.id)
        apdl.secnum(smeared_reinforcement_secnum_x)
        apdl.lesize("all", ndiv=40)
        apdl.amesh("all")
        apdl.ereinf()

        apdl.asel("s", "loc", "y", 0)
        apdl.aoffst("all", -50)
        apdl.asel("u", "loc", "y", 0)
        apdl.lsla("s")
        apdl.mat(nonlinear_steel_matid)
        apdl.type(mesh200_quad.id)
        apdl.secnum(smeared_reinforcement_secnum_z)
        apdl.lesize("all", ndiv=40)
        apdl.amesh("all")
        apdl.ereinf()

        footing_element_size_x = self.footing_lx / 30
        footing_element_size_y = self.footing_ly / 6
        footing_element_size_z = self.footing_lz / 30

        apdl.esel("s", "cent", "y", self.footing_ly - footing_element_size_y, self.footing_ly)
        apdl.esel(
            "r", "cent", "x", -self.column_lx / 2 - footing_element_size_x, self.column_lx / 2 + footing_element_size_x
        )
        apdl.esel(
            "r", "cent", "z", -self.column_lz / 2 - footing_element_size_z, self.column_lz / 2 + footing_element_size_z
        )
        apdl.esel("r", "ename", "", solid186.type)
        apdl.cm("under_column_elements", "elem")

        apdl.esel("s", "cent", "y", 0, self.footing_ly)
        apdl.esel("r", "ename", "", solid186.type)
        apdl.cmsel("u", "under_column_elements", "elem")

        apdl.emodif("all", "type", cpt216.id)
        apdl.emodif("all", "mat", damage_plasticity_concrete_matid)

        apdl.real(footing_soil_contact_real)
        apdl.block(
            x1=-self.soil_lx / 2,
            x2=self.soil_lx / 2,
            y1=0,
            y2=-self.soil_ly,
            z1=-self.soil_lz / 2,
            z2=self.soil_lz / 2,
        )
        apdl.vsel("s", "loc", "y", 0, -self.soil_ly)
        apdl.esize(ndiv=20)

        apdl.type(solid186.id)
        apdl.mat(linear_elastic_soil_matid)
        apdl.vmesh("all")

        apdl.esel("s", "cent", "y", 0, -500)
        apdl.esel("r", "cent", "x", -self.footing_lx / 2 - 500, self.footing_lx / 2 + 500)
        apdl.esel("r", "cent", "z", -self.footing_lz / 2 - 500, self.footing_lz / 2 + 500)
        apdl.emodif("all", "mat", soil_matid)

        apdl.esel("s", "cent", "y", 0, self.footing_ly)
        apdl.nsle()
        apdl.nsel("r", "loc", "y", 0)
        apdl.type(contact174_normal.id)
        apdl.esurf()

        apdl.esel("s", "cent", "y", 0, -self.soil_ly)
        apdl.nsle()
        apdl.nsel("r", "loc", "y", 0)
        apdl.type(target170.id)
        apdl.esurf()

        apdl.real(remote_contact_real)
        apdl.type(target170_mpc.id)
        apdl.tshap("pilo")
        load_pilot_node = apdl.n(x=self.e_x, y=self.footing_ly + self.column_ly + 10, z=self.e_z)
        apdl.e(load_pilot_node)

        apdl.nsel("s", "loc", "y", self.footing_ly + self.column_ly)
        apdl.type(contact174_mpc.id)
        apdl.esel("all")
        apdl.esurf()

        # solver
        apdl.run("/solu")

        apdl.ncnv(kstop=2)

        # apdl.acel(acel_y=9810)

        apdl.nsel("s", "node", "", load_pilot_node)
        apdl.d("all", "ux", 0)
        dy = (2 / 375) * self.footing_lx - 76 / 3
        dy = -25
        apdl.d("all", "uy", dy)
        apdl.d("all", "uz", 0)
        apdl.d("all", "roty", 0)

        apdl.nsel("s", "loc", "y", -self.soil_ly)
        apdl.d("all", "ux", 0)
        apdl.d("all", "uy", 0)
        apdl.d("all", "uz", 0)

        apdl.nsel("s", "loc", "x", self.soil_lx / 2)
        apdl.nsel("a", "loc", "x", -self.soil_lx / 2)
        apdl.d("all", "ux", 0)

        apdl.nsel("s", "loc", "z", self.soil_lz / 2)
        apdl.nsel("a", "loc", "z", -self.soil_lz / 2)
        apdl.d("all", "uz", 0)

        apdl.allsel("all")

        apdl.nlgeom("on")
        apdl.autots("on")
        apdl.nsubst(nsbmn=10, nsbstp=20, nsbmx=100)
        apdl.neqit(25)
        apdl.time(1)
        apdl.outres("all", "all")

        if solve:
            apdl.solve()
        apdl.save()

    @classmethod
    def from_case_number(cls, case_number: int):
        rng = random.Random(case_number)

        soil_type = rng.choice(soil_types)

        soil_density = rng.uniform(soil_type.density_range.min, soil_type.density_range.max)
        soil_density = soil_density * 1.0197e-7  # convert to kg/mm^3

        soil_material = SoilMaterial(
            name=soil_type.name,
            density=soil_density,
            modulus_of_elasticity=rng.uniform(
                soil_type.modulus_of_elasticity_range.min, soil_type.modulus_of_elasticity_range.max
            ),
            poissons_ratio=rng.uniform(soil_type.poissons_ratio_range.min, soil_type.poissons_ratio_range.max),
            cohesion=rng.uniform(soil_type.cohesion_range.min, soil_type.friction_angle_range.max) * 1e-3,
            friction_angle=rng.uniform(soil_type.friction_angle_range.min, soil_type.friction_angle_range.max),
        )

        concrete_compressive_strength = rng.uniform(30, 50)
        concrete_material = ConcreteMaterial(2400 * 1.0197e-7, 0.22, concrete_compressive_strength)

        footing_lx = rng.randint(1000, 4000)
        footing_lz = rng.randint(footing_lx // 2, footing_lx)
        footing_ly = rng.randint(int(0.1 * footing_lx), int(0.2 * footing_lx))
        footing_ly = max(footing_ly, 200)

        column_lx = rng.randint(250, 600)
        column_lz = rng.randint(250, 600)

        ec_type = rng.choice(["both", "x", "z", "none"])
        e_x = 0
        e_z = 0

        if ec_type == "both":
            e_x = rng.uniform(0, 250)
            e_z = rng.uniform(0, 250)

        elif ec_type == "x":
            e_x = rng.uniform(0, 250)

        elif ec_type == "z":
            e_z = rng.uniform(0, 250)

        rho_x = rng.uniform(0.0018, 0.05)
        rho_z = rng.uniform(0.0018, 0.05)

        return cls(
            footing_lx=footing_lx,
            footing_ly=footing_ly,
            footing_lz=footing_lz,
            column_lx=column_lx,
            column_lz=column_lz,
            soil_material=soil_material,
            concrete_material=concrete_material,
            rho_x=rho_x,
            rho_z=rho_z,
            e_x=e_x,
            e_z=e_z,
        )

    def print_case(self):
        s = ""
        s += f"{self.footing_lx=}\n"
        s += f"{self.footing_ly=}\n"
        s += f"{self.footing_lz=}\n"

        s += f"{self.column_lx=}\n"
        s += f"{self.column_lz=}\n"

        s += f"{self.soil_material.name=:.03}\n"
        s += f"{self.soil_material.cohesion=:.03}\n"
        s += f"{self.soil_material.friction_angle=:.03}\n"
        s += f"{self.soil_material.modulus_of_elasticity=:.03}\n"
        s += f"{self.soil_material.poissons_ratio=:.03}\n"
        s += f"{self.soil_material.density=:.03}\n"

        s += f"{self.concrete_material.compressive_strength=:.03}\n"

        s += f"{self.rho_x=:.03}\n"
        s += f"{self.rho_z=:.03}\n"

        s += f"{self.e_x=}\n"
        s += f"{self.e_z=}\n"

        print(s)
