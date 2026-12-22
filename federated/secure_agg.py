"""
Privacy & Security Extensions for Federated Aggregation.
Implements Differential Privacy (DP) gradient/weight clipping and noise injection.
"""

import math
import torch
from typing import Dict


_NON_DP_BUFFER_TOKENS = ("running_mean", "running_var", "num_batches_tracked")


class SecureAggregatorHelper:
    """
    Applies Local Differential Privacy (LDP) constraints to client weight updates
    to prevent inference attacks regarding local SDN topology or user traffic.
    Skips non-parameter BatchNorm tracking buffers to avoid corrupting layer statistics.
    """

    def __init__(self, clip_norm: float = 1.0, noise_std: float = 0.001):
        self.clip_norm = clip_norm
        self.noise_std = noise_std

    @staticmethod
    def _is_dp_eligible(key: str, tensor: torch.Tensor) -> bool:
        if not tensor.is_floating_point():
            return False
        return not any(token in key for token in _NON_DP_BUFFER_TOKENS)

    def sanitize_weights(
        self, client_state_dict: Dict[str, torch.Tensor], global_state_dict: Dict[str, torch.Tensor]
    ) -> Dict[str, torch.Tensor]:
        """
        Calculates delta (w_local - w_global) over trainable floating-point parameters,
        clips total L2 norm to clip_norm, adds Gaussian noise, and preserves BatchNorm
        buffers intact.
        """
        sanitized_state = {}
        total_norm_sq = 0.0
        deltas = {}
        for key, tensor in client_state_dict.items():
            if not self._is_dp_eligible(key, tensor):
                continue
            delta = tensor.float() - global_state_dict[key].float()
            deltas[key] = delta
            total_norm_sq += torch.sum(delta ** 2).item()

        total_norm = (total_norm_sq ** 0.5) + 1e-9
        clip_coeff = min(1.0, self.clip_norm / total_norm)

        for key, tensor in client_state_dict.items():
            if key not in deltas:
                sanitized_state[key] = tensor.clone()
                continue
            clipped_delta = deltas[key] * clip_coeff
            if self.noise_std > 0:
                noise = torch.randn_like(clipped_delta) * self.noise_std
                clipped_delta = clipped_delta + noise
            sanitized_state[key] = (global_state_dict[key].float() + clipped_delta).to(
                tensor.dtype
            )

        return sanitized_state

    def estimate_epsilon(
        self, num_rounds: int, num_clients: int = 1, delta: float = 1e-5
    ) -> float:
        """
        Estimates cumulative (epsilon, delta)-DP privacy budget using standard
        Gaussian mechanism composition over communication rounds:
          sigma_eff = noise_std / clip_norm
          eps_total = sqrt(2 * num_rounds * ln(1.25 / delta)) / sigma_eff
        Returns float('inf') when noise_std <= 0.
        """
        if self.noise_std <= 0 or num_rounds <= 0:
            return float("inf")
        sigma_eff = max(1e-9, (self.noise_std * math.sqrt(max(1, num_clients))) / max(1e-9, self.clip_norm))
        eps = math.sqrt(2.0 * num_rounds * math.log(1.25 / max(1e-12, delta))) / sigma_eff
        return round(float(eps), 4)
