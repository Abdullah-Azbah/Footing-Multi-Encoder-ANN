import os
import re
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from colorama import Fore
from ansys.mapdl.core import Mapdl
from scipy.interpolate import griddata
from scipy.ndimage import gaussian_filter
from PunchingML import ResultSet
from PunchingML import Case
from PunchingML import FEMResult


def find_apdl():
    bases = [r"C:\Program Files\ANSYS Inc", r"C:\Program Files (x86)\ANSYS Inc"]

    for base in bases:
        if not os.path.exists(base):
            continue

        versions = os.listdir(base)
        versions = filter(lambda x: re.match("v\d{3}", x), versions)
        versions = sorted(versions, reverse=True)

        versions = list(versions)
        if len(versions) == 0:
            continue

        for version in versions:
            ansys_exec_path = os.path.join(base, version, r"ansys\bin\winx64\MAPDL.exe")
            if os.path.exists(ansys_exec_path):
                return ansys_exec_path

    raise FileNotFoundError("\n\n\n[error] ANSYS not found!!")


def save_case(apdl: Mapdl, case: Case, path: str):
    max_substep = apdl.post_processing.nsets
    converged = apdl.solution.converged
    if not converged:
        max_substep = max_substep - 1

    apdl.run("/post1")
    times = apdl.post_processing.time_values[0:max_substep]
    results = []

    for n, time_value in enumerate(times, 1):
        apdl.set(sbstep=n)
        apdl.esel("s", "ename", "", "cpt216")
        apdl.nsle("s", "corner")
        apdl.nsel("r", "loc", "y", 0)

        nodal_coordinates = apdl.mesh.nodes[:, [0, 2]]
        nodal_displacements = apdl.post_processing.nodal_displacement("y")
        nodal_stresses = apdl.post_processing.nodal_component_stress("y")

        apdl.nsel("s", "loc", "y", case.footing_ly + case.column_ly + 10)
        load = apdl.prrsol(lab="FY").to_dataframe(columns=["NODE", "FY"]).loc[0, "FY"]
        displacement = apdl.post_processing.nodal_displacement("y")[0]

        result = FEMResult(time_value, nodal_coordinates, load, displacement, nodal_displacements, nodal_stresses)
        results.append(result)

    case_result_set = ResultSet(
        footing_lx=case.footing_lx,
        footing_lz=case.footing_lz,
        footing_t=case.footing_ly,
        column_lx=case.column_lx,
        column_lz=case.column_lz,
        concrete_fc=case.concrete_material.compressive_strength,
        e_x=case.e_x,
        e_z=case.e_z,
        rho_x=case.rho_x,
        rho_z=case.rho_z,
        soil_ex=case.soil_material.modulus_of_elasticity,
        soil_nuxy=case.soil_material.poissons_ratio,
        results=results,
    )
    case_result_set.save(path)
