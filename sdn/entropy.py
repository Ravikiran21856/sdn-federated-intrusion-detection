"""
Shannon Port Entropy Analyzer for SDN Tier-2 Flow Triage.
Distinguishes legitimate low-entropy bulk transfers from high-entropy reconnaissance scans.
"""

import math
from collections import Counter
from typing import Dict, List, Any


class ShannonEntropyAnalyzer:
    """
    Computes Shannon Entropy H(X) = -sum(p_i * log2(p_i)) over destination port distributions
    to protect legitimate bulk transfers from false anomaly drops and detect port scanning.
    """

    def __init__(
        self,
        low_entropy_threshold: float = 1.0,
        high_entropy_threshold: float = 3.5,
    ):
        self.low_entropy_threshold = low_entropy_threshold
        self.high_entropy_threshold = high_entropy_threshold

    @staticmethod
    def compute_entropy(ports: List[int]) -> float:
        """
        Calculates Shannon entropy (in bits) over a sequence of destination ports.
        Returns 0.0 for empty or single-port homogeneous flows.
        """
        if not ports:
            return 0.0

        total = len(ports)
        counts = Counter(ports)
        entropy = 0.0
        for count in counts.values():
            p = count / total
            if p > 0:
                entropy -= p * math.log2(p)
        return round(float(entropy), 4)

    def evaluate_flow(
        self,
        ports: List[int],
        total_bytes: float = 0.0,
        total_packets: float = 1.0,
    ) -> Dict[str, Any]:
        """
        Classifies a flow window based on port entropy and payload density:
        - BULK_WHITELIST: H(X) < low_entropy_threshold and high average packet size (> 700 bytes)
        - PORT_SCAN_ALERT: H(X) > high_entropy_threshold
        - PASS_TO_VAE: Ambiguous or moderate entropy forwarded to Tier-3 Beta-VAE
        """
        entropy = self.compute_entropy(ports)
        avg_pkt_size = total_bytes / max(1.0, total_packets)

        if entropy < self.low_entropy_threshold and avg_pkt_size >= 700.0:
            classification = "BULK_WHITELIST"
            reason = (
                f"Low destination port entropy (H={entropy:.3f} < {self.low_entropy_threshold}) "
                f"with sustained payload density ({avg_pkt_size:.0f} B/pkt); safe bulk transfer."
            )
        elif entropy > self.high_entropy_threshold:
            classification = "PORT_SCAN_ALERT"
            reason = (
                f"High destination port dispersion (H={entropy:.3f} > {self.high_entropy_threshold}); "
                f"consistent with active port reconnaissance."
            )
        else:
            classification = "PASS_TO_VAE"
            reason = (
                f"Nominal port entropy (H={entropy:.3f}); forwarding feature vector to Tier-3 Beta-VAE."
            )

        return {
            "entropy": entropy,
            "unique_ports": len(set(ports)),
            "sample_count": len(ports),
            "avg_packet_bytes": round(avg_pkt_size, 2),
            "classification": classification,
            "reason": reason,
        }
