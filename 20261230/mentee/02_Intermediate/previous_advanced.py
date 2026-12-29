"""12/28 s05_model과 12/29 s04_model의 추론용 구조를 가져왔습니다."""
import torch
from torch import nn

def stage(n_in, n_out, p):
    return nn.Sequential(nn.Linear(n_in, n_out), nn.BatchNorm1d(n_out),
                         nn.ReLU(), nn.Dropout(p))


class ResidualBlock(nn.Module):
    def __init__(self):
        super().__init__()
        self.down = stage(64, 32, 0.2)
        self.up = nn.Linear(32, 64)
        self.norm = nn.BatchNorm1d(64)
        self.relu = nn.ReLU()

    def forward(self, x):
        z = self.down(x)
        delta = self.norm(self.up(z))
        return self.relu(x + delta)


class Model(nn.Module):
    def __init__(self, n_inputs, n_classes, drop=0.0):
        super().__init__()
        self.stem = stage(n_inputs, 64, 0.0)
        self.blocks = nn.Sequential(ResidualBlock(), ResidualBlock(), ResidualBlock())
        self.reduce = nn.Linear(64, 16)
        self.relu = nn.ReLU()
        self.drop = nn.Dropout(0.2)
        self.head = nn.Linear(16, n_classes)
        self.dropout = nn.Dropout(drop)  # 7교시 실험용 추가 Dropout

    def forward(self, x):
        h = self.blocks(self.stem(x))
        h = self.drop(self.relu(self.reduce(h)))
        return self.head(self.dropout(h))



def head(channels, k):
    return nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(1), nn.Linear(channels, k))


def conv_bn(a, b):
    return nn.Sequential(nn.Conv2d(a, b, 3, padding=1, bias=False), nn.BatchNorm2d(b))


class Residual(nn.Module):
    def __init__(self, c):
        super().__init__()
        self.f = nn.Sequential(conv_bn(c, c), nn.ReLU(), conv_bn(c, c))

    def forward(self, x):
        update = self.f(x)
        assert x.shape == update.shape
        return torch.relu(x + update)


def advanced(k):
    layers = []
    a = 3
    for b in (32, 64, 128):
        layers.extend([conv_bn(a, b), nn.ReLU(), nn.MaxPool2d(2), Residual(b)])
        a = b
    return nn.Sequential(*layers, head(128, k))


build = advanced
