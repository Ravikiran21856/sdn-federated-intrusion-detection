"""
Real-World CSV Dataset Loader for AEGISNET (CIC-IDS2017 / InSDN compatible).
Maps common SDN/flow CSV column names onto the 16 canonical DataConfig features,
cleans missing/infinite values, and partitions benign traffic across non-IID FL domains.
"""

import csv
import os
from typing import Dict, Any, List, Optional, Sequence
import numpy as np

from config import DataConfig

# Canonical feature -> accepted column aliases (lowercased, stripped)
FEATURE_ALIASES: Dict[str, List[str]] = {
    "flow_duration": ["flow_duration", "flow duration", "duration"],
    "total_fwd_packets": ["total_fwd_packets", "total fwd packets", "tot fwd pkts", "fwd_pkts"],
    "total_bwd_packets": ["total_bwd_packets", "total backward packets", "tot bwd pkts", "bwd_pkts"],
    "total_fwd_bytes": ["total_fwd_bytes", "total length of fwd packets", "totlen fwd pkts", "fwd_bytes"],
    "total_bwd_bytes": ["total_bwd_bytes", "total length of bwd packets", "totlen bwd pkts", "bwd_bytes"],
    "flow_bytes_per_sec": ["flow_bytes_per_sec", "flow bytes/s", "flow byts/s", "bytes_sec"],
    "flow_packets_per_sec": ["flow_packets_per_sec", "flow packets/s", "flow pkts/s", "pkts_sec"],
    "packet_iat_mean": ["packet_iat_mean", "flow iat mean", "iat_mean"],
    "packet_iat_std": ["packet_iat_std", "flow iat std", "iat_std"],
    "syn_flag_ratio": ["syn_flag_ratio", "syn flag count", "syn flag cnt", "syn_ratio"],
    "fin_flag_ratio": ["fin_flag_ratio", "fin flag count", "fin flag cnt", "fin_ratio"],
    "rst_flag_ratio": ["rst_flag_ratio", "rst flag count", "rst flag cnt", "rst_ratio"],
    "ack_flag_ratio": ["ack_flag_ratio", "ack flag count", "ack flag cnt", "ack_ratio"],
    "fwd_header_len": ["fwd_header_len", "fwd header length", "fwd header len"],
    "bwd_header_len": ["bwd_header_len", "bwd header length", "bwd header len"],
    "flow_symmetry_ratio": ["flow_symmetry_ratio", "down/up ratio", "flow_symmetry"],
}

LABEL_ALIASES = ["label", "class", "attack_cat", "target"]


def _resolve_column(header_map: Dict[str, str], aliases: Sequence[str]) -> Optional[str]:
    for alias in aliases:
        if alias in header_map:
            return header_map[alias]
    return None


def _safe_float(value: Any, default: float = 0.0) -> float:
    try:
        num = float(value)
        if np.isnan(num) or np.isinf(num):
            return default
        return num
    except (TypeError, ValueError):
        return default


def load_csv_federated_environment(
    csv_path: str,
    config: DataConfig = DataConfig(),
    zero_day_labels: Optional[Sequence[str]] = None,
    test_ratio: float = 0.3,
) -> Dict[str, Any]:
    """
    Loads a CIC-IDS2017 / InSDN-formatted CSV file into the same dict contract as
    SDNTrafficGenerator.generate_federated_environment().

    Label encoding:
      0 = Benign / Normal
      1 = Known Attack
      2 = Zero-Day Attack (matches any substring in zero_day_labels)
    """
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Dataset CSV not found: {csv_path}")

    zd_tokens = [tok.lower() for tok in (zero_day_labels or ["slowloris", "infiltration", "heartbleed", "zero-day", "zeroday", "covert"])]

    features_list: List[List[float]] = []
    labels_list: List[int] = []

    with open(csv_path, "r", encoding="utf-8", errors="replace", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            raise ValueError("CSV file has no header row")

        header_map = {col.strip().lower(): col for col in reader.fieldnames if col}
        feature_cols: List[Optional[str]] = [
            _resolve_column(header_map, FEATURE_ALIASES[name]) for name in config.feature_names
        ]
        label_col = _resolve_column(header_map, LABEL_ALIASES)

        for row in reader:
            vec = [_safe_float(row.get(col)) if col else 0.0 for col in feature_cols]
            # Derive symmetry ratio if not directly provided
            if feature_cols[15] is None:
                fwd_p, bwd_p = max(0.0, vec[1]), max(0.0, vec[2])
                vec[15] = min(fwd_p, bwd_p) / (max(fwd_p, bwd_p) + 1e-5)

            raw_label = str(row.get(label_col, "BENIGN")).strip().lower() if label_col else "benign"
            if raw_label in {"0", "benign", "normal"}:
                lbl = 0
            elif any(tok in raw_label for tok in zd_tokens) or raw_label == "2":
                lbl = 2
            else:
                lbl = 1

            features_list.append(vec)
            labels_list.append(lbl)

    if not features_list:
        raise ValueError(f"CSV file '{csv_path}' contained no data rows")

    X = np.asarray(features_list, dtype=np.float32)
    y = np.asarray(labels_list, dtype=np.int64)

    benign_idx = np.where(y == 0)[0]
    attack_idx = np.where(y > 0)[0]

    if len(benign_idx) < config.num_clients:
        raise ValueError("Insufficient benign rows to partition across FL clients")

    rng = np.random.RandomState(config.seed)
    rng.shuffle(benign_idx)

    n_benign_test = max(1, int(len(benign_idx) * test_ratio))
    benign_test_idx = benign_idx[:n_benign_test]
    benign_train_idx = benign_idx[n_benign_test:]

    # Partition benign training samples across domains
    splits = np.array_split(benign_train_idx, config.num_clients)
    client_train_data = [X[s] for s in splits]

    test_idx = np.concatenate([benign_test_idx, attack_idx]) if len(attack_idx) > 0 else benign_test_idx
    rng.shuffle(test_idx)

    return {
        "client_train_data": client_train_data,
        "test_features": X[test_idx],
        "test_labels": y[test_idx],
        "feature_names": config.feature_names,
    }
