import numpy as np


class FEMResult:
    def __init__(
        self,
        time: float,
        nodal_coordinates: np.ndarray,
        load: float,
        displacement: float,
        nodal_displacements: np.ndarray,
        nodal_stresses: np.ndarray,
    ):
        self.time = time
        self.load = load
        self.displacement = displacement
        self.nodal_coordinates = nodal_coordinates
        self.nodal_displacements = nodal_displacements
        self.nodal_stresses = nodal_stresses
