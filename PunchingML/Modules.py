import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pprint import pprint
from sklearn.neighbors import KNeighborsRegressor
import time
import torch
import torch.nn as nn
import math
from torch.utils.data import TensorDataset, DataLoader
import torch.optim as optim
from sklearn.preprocessing import MinMaxScaler


class ResBlock(nn.Module):
    def __init__(self, dim):
        super().__init__()
        self.block = nn.Sequential(nn.Linear(dim, dim), nn.SiLU(), nn.Linear(dim, dim))
        self.act = nn.SiLU()

    def forward(self, x):
        return self.act(x + self.block(x))


class FourierFeatures(nn.Module):
    def __init__(self, in_features=2, num_frequencies=16):
        super().__init__()
        self.num_frequencies = num_frequencies

        freq_bands = 2.0 ** torch.arange(num_frequencies)
        self.register_buffer("freq_bands", freq_bands)

    def forward(self, x):
        angles = x.unsqueeze(-1) * (math.pi * self.freq_bands)

        sin_feats = torch.sin(angles)
        cos_feats = torch.cos(angles)

        out = torch.cat([x, sin_feats.flatten(1), cos_feats.flatten(1)], dim=-1)
        return out


class ResFootingNet(nn.Module):
    def __init__(self):
        super().__init__()

        self.footing_encoder = nn.Sequential(
            nn.Linear(8, 256), nn.SiLU(), ResBlock(256), ResBlock(256), ResBlock(256), nn.Linear(256, 128)
        )

        self.soil_encoder = nn.Sequential(
            nn.Linear(4, 256), nn.SiLU(), ResBlock(256), ResBlock(256), ResBlock(256), nn.Linear(256, 128)
        )

        self.load_encoder = nn.Sequential(
            nn.Linear(3, 256), nn.SiLU(), ResBlock(256), ResBlock(256), ResBlock(256), nn.Linear(256, 128)
        )

        self.fourier = FourierFeatures(num_frequencies=16)
        spatial_dim = 2 + 2 * 16 * 2
        self.spatial_encoder = nn.Sequential(nn.Linear(spatial_dim, 128), nn.SiLU(), ResBlock(128), ResBlock(128))

        self.fusion = nn.Sequential(
            nn.Linear(512, 256),
            nn.SiLU(),
            ResBlock(256),
            ResBlock(256),
            ResBlock(256),
            nn.Linear(256, 128),
            nn.SiLU(),
            nn.Linear(128, 2),
        )

    def forward(self, footing_props, soil_props, loading, xy):
        f1 = self.footing_encoder(footing_props)
        f2 = self.soil_encoder(soil_props)
        f3 = self.load_encoder(loading)
        f4 = self.spatial_encoder(self.fourier(xy))
        x = torch.cat([f1, f2, f3, f4], dim=-1)
        return self.fusion(x)
