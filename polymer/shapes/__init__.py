"""Shapes: common networks and parts, ready to use."""

from .alex_net import AlexNet
from .max_pool import MaxPool
from .mlp import MLP
from .res_block import ResBlock
from .res_net import ResNet
from .switch import Switch

__all__ = ["MLP", "AlexNet", "MaxPool", "ResBlock", "ResNet", "Switch"]
