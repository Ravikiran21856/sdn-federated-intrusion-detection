"""
Ablation & Baseline Benchmark Suite for AEGISNET.
Compares:
  1. FedProx + Beta-VAE + Local DP (proposed AEGISNET)
  2. FedProx + Beta-VAE (no DP noise)
  3. FedAvg + Beta-VAE (no proximal regularization)
  4. Isolation Forest baseline (classical unsupervised detector)
Exports structured results to output/ablation_results.json.
"""

import os
import json
import numpy as np
import torch
from torch.utils.data import DataLoader
from sklearn.ensemble import IsolationForest
from typing import Dict, Any, List

from config import ModelConfig, FederatedConfig, SDNConfig, DataConfig, OUTPUT_DIR
from data.generator import SDNTrafficGenerator
from data.preprocessor import FlowDataPreprocessor
from data.dataset import FlowDataset
from federated.client import SDNClient
from federated.server import FederatedServer
from evaluation.metrics import IDSEvaluator


def _run_federated_variant(
    name: str,
    env_data: Dict[str, Any],
    preprocessor: FlowDataPreprocessor,
    model_cfg: ModelConfig,
    fed_cfg: FederatedConfig,
    sdn_cfg: SDNConfig,
    device: str,
    seed: int,
) -> Dict[str, Any]:
    torch.manual_seed(seed)
    np.random.seed(seed)

    loaders = [
        DataLoader(FlowDataset(preprocessor.transform(raw)), batch_size=fed_cfg.batch_size, shuffle=True)
        for raw in env_data["client_train_data"]
    ]
    clients = [
        SDNClient(i, loaders[i], model_cfg, fed_cfg, device)
        for i in range(fed_cfg.num_clients)
    ]
    server = FederatedServer(clients, model_cfg, fed_cfg, device)
    history = server.train()
    threshold = server.calibrate_global_threshold(sdn_cfg.threshold_percentile)

    test_norm = preprocessor.transform(env_data["test_features"])
    test_tensor = torch.tensor(test_norm, dtype=torch.float32).to(device)
    scores = server.global_model.compute_anomaly_score(test_tensor).cpu().numpy()
    metrics = IDSEvaluator.evaluate(env_data["test_labels"], scores, threshold)
    dp_eps = history[-1].get("dp_epsilon") if history else None
    return {
        "variant": name,
        "aggregation": fed_cfg.aggregation_method,
        "fedprox_mu": fed_cfg.fedprox_mu,
        "dp_noise_std": fed_cfg.dp_noise_std,
        "dp_epsilon": dp_eps,
        "metrics": metrics,
    }


def _run_isolation_forest_baseline(
    env_data: Dict[str, Any],
    preprocessor: FlowDataPreprocessor,
    seed: int,
    percentile: float = 95.0,
) -> Dict[str, Any]:
    train_norm = np.vstack([preprocessor.transform(raw) for raw in env_data["client_train_data"]])
    test_norm = preprocessor.transform(env_data["test_features"])

    iso = IsolationForest(n_estimators=100, contamination="auto", random_state=seed)
    iso.fit(train_norm)

    # Negate decision_function so higher score = more anomalous
    train_scores = -iso.decision_function(train_norm)
    threshold = float(np.percentile(train_scores, percentile))
    test_scores = -iso.decision_function(test_norm)
    metrics = IDSEvaluator.evaluate(env_data["test_labels"], test_scores, threshold)
    return {
        "variant": "Isolation Forest (Centralized Baseline)",
        "aggregation": "centralized",
        "fedprox_mu": 0.0,
        "dp_noise_std": 0.0,
        "dp_epsilon": None,
        "metrics": metrics,
    }


def run_ablation(
    num_rounds: int = 5,
    samples_per_client: int = 800,
    test_samples: int = 1000,
    output_path: str = os.path.join(OUTPUT_DIR, "ablation_results.json"),
) -> List[Dict[str, Any]]:
    data_cfg = DataConfig(num_samples_per_client=samples_per_client, test_samples=test_samples)
    model_cfg = ModelConfig()
    sdn_cfg = SDNConfig()
    device = "cuda" if torch.cuda.is_available() else "cpu"

    env_data = SDNTrafficGenerator(data_cfg).generate_federated_environment()
    preprocessor = FlowDataPreprocessor()
    preprocessor.fit_federated(env_data["client_train_data"])

    variants = [
        ("AEGISNET (FedProx + LDP)", FederatedConfig(num_rounds=num_rounds, aggregation_method="fedprox", fedprox_mu=0.01, dp_noise_std=0.001)),
        ("FedProx (No DP)", FederatedConfig(num_rounds=num_rounds, aggregation_method="fedprox", fedprox_mu=0.01, dp_noise_std=0.0)),
        ("FedAvg (No Proximal, No DP)", FederatedConfig(num_rounds=num_rounds, aggregation_method="fedavg", fedprox_mu=0.0, dp_noise_std=0.0)),
    ]

    results = [
        _run_federated_variant(name, env_data, preprocessor, model_cfg, cfg, sdn_cfg, device, data_cfg.seed)
        for name, cfg in variants
    ]
    results.append(_run_isolation_forest_baseline(env_data, preprocessor, data_cfg.seed, sdn_cfg.threshold_percentile))

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print(f"[+] Saved ablation benchmark results to {output_path}")
    for r in results:
        m = r["metrics"]
        print(
            f"  - {r['variant']:<38} | AUC={m['roc_auc']*100:5.2f}% | "
            f"F1={m['f1_score']*100:5.2f}% | ZeroDay={m['zero_day_detection_rate']*100:5.2f}% | "
            f"FPR={m['false_positive_rate']*100:5.2f}%"
        )
    return results


if __name__ == "__main__":
    run_ablation()
