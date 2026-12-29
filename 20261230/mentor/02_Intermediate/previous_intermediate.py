"""12/28 s05_model과 12/29 s04_model의 추론용 구조를 가져왔습니다."""
import torch
from torch import nn

def stage(n_in, n_out, p):
    norm = nn.BatchNorm1d(n_out)
    mask = nn.Dropout(p)
    return nn.Sequential(nn.Linear(n_in, n_out), norm, nn.ReLU(), mask)


class Model(nn.Module):
    def __init__(self, n_inputs, n_classes, drop=0.0):
        super().__init__()
        self.first = stage(n_inputs, 64, 0.3)
        self.second = stage(64, 32, 0.2)
        self.third = nn.Linear(32, 16)
        self.relu = nn.ReLU()
        self.head = nn.Linear(16, n_classes)
        self.dropout = nn.Dropout(drop)  # 7교시 실험용 추가 Dropout

    def forward(self, x):
        x = self.first(x)
        x = self.second(x)
        x = self.relu(self.third(x))
        return self.head(self.dropout(x))



def head(channels, k):
    return nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(1), nn.Linear(channels, k))


def pair(a, b):
    layers = [nn.Conv2d(a, b, 3, padding=1, bias=False), nn.BatchNorm2d(b), nn.ReLU()]
    layers.extend(
        [
            nn.Conv2d(b, b, 3, padding=1, bias=False),
            nn.BatchNorm2d(b),
            nn.ReLU(),
            nn.MaxPool2d(2),
        ]
    )
    return nn.Sequential(*layers)


def intermediate(k):
    blocks = [pair(3, 32), pair(32, 64), pair(64, 128)]
    return nn.Sequential(*blocks, nn.Dropout(0.3), head(128, k))


build = intermediate
