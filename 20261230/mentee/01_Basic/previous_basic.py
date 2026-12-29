"""12/28 s05_model과 12/29 s04_model의 추론용 구조를 가져왔습니다."""
import torch
from torch import nn

class Model(nn.Module):
    def __init__(self, n_inputs, n_classes, drop=0.0):
        super().__init__()
        self.fc1 = nn.Linear(n_inputs, 32)
        self.fc2 = nn.Linear(32, 16)
        self.head = nn.Linear(16, n_classes)
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(drop)  # 기본 0. 7교시 한 조건에서만 확률을 높입니다.

    def forward(self, x):
        x = self.relu(self.fc1(x))
        x = self.relu(self.fc2(x))
        return self.head(self.dropout(x))  # 분류 점수를 그대로 반환합니다.



def head(channels, k):
    return nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(1), nn.Linear(channels, k))


def basic(k):
    layers = [nn.Conv2d(3, 32, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2)]
    layers.extend(
        [
            nn.Conv2d(32, 64, 3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Dropout(0.2),
            head(64, k),
        ]
    )
    return nn.Sequential(*layers)


build = basic
