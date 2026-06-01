import seaborn as sns

result_columns = []
random_state = 1001

cmap = sns.diverging_palette(230, 20, as_cmap=True)
sigma = 4

prediction_input_columns = [
    "footing_lx",
    "footing_t",
    "footing_lz",
    "column_lx",
    "column_lz",
    "rho_x",
    "rho_z",
    "e_x",
    "e_z",
    "soil_ex",
    "soil_nuxy",
    "soil_c",
    "soil_phi",
    "concrete_fc",
    "load",
    "x_norm",
    "z_norm",
]

footing_input_columns = [
    "footing_lx",
    "footing_t",
    "footing_lz",
    "column_lx",
    "column_lz",
    "rho_x",
    "rho_z",
    "concrete_fc",
]
soil_input_column = ["soil_ex", "soil_nuxy", "soil_c", "soil_phi"]
loading_input_columns = ["e_x", "e_z", "load"]
location_input_columns = ["x_norm", "z_norm"]
