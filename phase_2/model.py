"""Shared network and the exact heat-equation residual used by the PINN."""

import math

import torch
from torch import nn

from phase_1.reduced_order import DEFAULT


class SeamNet(nn.Module):
    """Inputs [x_m,t_s,power_w,speed_m_s,asymmetry]; outputs [C,mm,mm]."""

    def __init__(self, width: int = 32):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(5, width), nn.Tanh(), nn.Linear(width, width),
                                 nn.Tanh(), nn.Linear(width, width), nn.Tanh(),
                                 nn.Linear(width, 3))

    def forward(self, physical: torch.Tensor) -> torch.Tensor:
        x, t, power, speed, asymmetry = physical.unbind(-1)
        phase = t * speed / DEFAULT.length_m
        normalized = torch.stack((2 * x / DEFAULT.length_m - 1,
                                  phase / DEFAULT.end_phase * 2 - 1,
                                  (power - 3500.0) / 1000.0,
                                  (speed - 0.0055) / 0.0025,
                                  asymmetry), dim=-1)
        scaled = self.net(normalized)
        return torch.stack((DEFAULT.ambient_c + DEFAULT.temperature_scale_c * scaled[:, 0],
                            DEFAULT.lateral_scale_mm * scaled[:, 1],
                            DEFAULT.vertical_scale_mm * scaled[:, 2]), dim=-1)


def normalized_target_loss(pred: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
    scales = pred.new_tensor([DEFAULT.temperature_scale_c, 1.0, 0.45])
    return (((pred - target) / scales) ** 2).mean()


def continuous_source(x: torch.Tensor, t: torch.Tensor, power: torch.Tensor,
                      speed: torch.Tensor) -> torch.Tensor:
    """Temperature rate in C/s from a finite-domain normalized Gaussian."""
    sigma = DEFAULT.source_sigma_m
    center = speed * t
    root2 = math.sqrt(2.0)
    integral = math.sqrt(math.pi / 2.0) * sigma * (
        torch.erf((DEFAULT.length_m - center) / (root2 * sigma))
        - torch.erf(-center / (root2 * sigma)))
    gaussian = torch.exp(-0.5 * ((x - center) / sigma) ** 2) / integral.clamp_min(1e-8)
    active = (t < DEFAULT.length_m / speed).to(x.dtype)
    return active * power * gaussian / (
        DEFAULT.density_kg_m3 * DEFAULT.heat_capacity_j_kg_k * DEFAULT.heated_area_m2)


def heat_residual(model: SeamNet, inputs: torch.Tensor) -> torch.Tensor:
    """Autograd residual of the same heat equation used by the simulator."""
    inputs = inputs.detach().clone().requires_grad_(True)
    predicted = model(inputs)[:, 0]
    gradient = torch.autograd.grad(predicted.sum(), inputs, create_graph=True)[0]
    second_x = torch.autograd.grad(gradient[:, 0].sum(), inputs, create_graph=True)[0][:, 0]
    x, t, power, speed, _ = inputs.unbind(-1)
    return (gradient[:, 1] - DEFAULT.diffusivity_m2_s * second_x
            - continuous_source(x, t, power, speed)
            + DEFAULT.cooling_per_s * (predicted - DEFAULT.ambient_c))


def initial_boundary_loss(model: SeamNet, inputs: torch.Tensor) -> torch.Tensor:
    initial = inputs.detach().clone()
    initial[:, 1] = 0.0
    p0 = model(initial)
    ic = (((p0[:, 0] - DEFAULT.ambient_c) / DEFAULT.temperature_scale_c) ** 2
          + p0[:, 1] ** 2 + (p0[:, 2] / DEFAULT.vertical_scale_mm) ** 2).mean()
    boundary = inputs.detach().clone()
    boundary[:len(boundary)//2, 0] = 0.0
    boundary[len(boundary)//2:, 0] = DEFAULT.length_m
    boundary.requires_grad_(True)
    bp = model(boundary)
    dtdx = torch.autograd.grad(bp[:, 0].sum(), boundary, create_graph=True)[0][:, 0]
    bc = ((dtdx * DEFAULT.length_m / DEFAULT.temperature_scale_c) ** 2
          + bp[:, 1] ** 2 + (bp[:, 2] / DEFAULT.vertical_scale_mm) ** 2).mean()
    return ic + 0.1 * bc
