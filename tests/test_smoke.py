from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "run_gmm.py"


def prepare(tmp_path: Path) -> Path:
    curves = tmp_path / "curves.csv"
    subprocess.run(
        [sys.executable, str(ROOT / "examples/generate_smoke_curves.py"), "--output-file", str(curves)],
        check=True,
        text=True,
        capture_output=True,
    )
    return curves


def run_cli(tmp_path: Path, output_name: str, *extra_args: str) -> Path:
    curves = prepare(tmp_path)
    output = tmp_path / output_name
    command = [
        sys.executable,
        str(SCRIPT),
        "--curves",
        str(curves),
        "--output-dir",
        str(output),
        "--train-start",
        "2022-12-20",
        "--train-end",
        "2023-01-12",
        "--n-clusters",
        "3",
        "--random-state",
        "7",
        *extra_args,
    ]
    result = subprocess.run(command, text=True, capture_output=True)
    assert result.returncode == 0, result.stderr
    return output


def test_smoke_is_deterministic_and_emits_ranked_envelope(tmp_path: Path) -> None:
    first = run_cli(tmp_path / "first", "out")
    second = run_cli(tmp_path / "second", "out")
    first_output = first / "."
    second_output = second / "."
    envelope_a = json.loads((first_output / "ranked_factor_set.json").read_text(encoding="utf-8"))
    envelope_b = json.loads((second_output / "ranked_factor_set.json").read_text(encoding="utf-8"))
    assert envelope_a["$contract"]["profile"] == "ranked-factor-set"
    stable_a = [
        {key: value for key, value in record.items() if key != "lineage"}
        for record in envelope_a["payload"]["records"]
    ]
    stable_b = [
        {key: value for key, value in record.items() if key != "lineage"}
        for record in envelope_b["payload"]["records"]
    ]
    assert stable_a == stable_b
    sha_a = envelope_a["payload"]["records"][0]["lineage"]["sources"][0]["sha256"]
    sha_b = envelope_b["payload"]["records"][0]["lineage"]["sources"][0]["sha256"]
    assert sha_a == sha_b
    assignments_a = pd.read_csv(first_output / "cluster_assignments.csv")
    assignments_b = pd.read_csv(second_output / "cluster_assignments.csv")
    pd.testing.assert_frame_equal(assignments_a, assignments_b)
    assert assignments_a["representative"].sum() == 3
    factor_order = json.loads((first_output / "factor_order.json").read_text(encoding="utf-8"))
    posterior = np.load(first_output / "membership_probabilities.npy", allow_pickle=False)
    assert posterior.shape == (len(factor_order), 3)
    np.testing.assert_allclose(posterior.sum(axis=1), 1.0)
    assignments_by_factor = assignments_a.set_index("factor").loc[factor_order]
    np.testing.assert_array_equal(posterior.argmax(axis=1), assignments_by_factor["cluster"].to_numpy())
    assert np.isfinite(assignments_by_factor[
        ["membership_probability", "membership_margin", "membership_entropy"]
    ].to_numpy()).all()
    np.testing.assert_allclose(
        posterior.max(axis=1),
        assignments_by_factor["membership_probability"].to_numpy(),
    )
    metadata = json.loads((first_output / "method_metadata.json").read_text(encoding="utf-8"))
    parameters = metadata["parameters"]
    assert parameters["n_init"] == 5
    assert parameters["max_iter"] == 300
    assert sum(parameters["component_members"]) == len(factor_order)
    assert parameters["lower_bound"] == parameters["lower_bound"]


def test_invalid_gmm_parameters_fail_explicitly(tmp_path: Path) -> None:
    curves = prepare(tmp_path)
    cases = [
        ("n_init", "--n-init", "0", "n-init and max-iter must be positive"),
        ("max_iter", "--max-iter", "0", "n-init and max-iter must be positive"),
        ("reg_covar", "--reg-covar", "0", "reg-covar must be positive and finite"),
    ]
    for name, option, value, message in cases:
        result = subprocess.run([
            sys.executable,
            str(SCRIPT),
            "--curves",
            str(curves),
            "--output-dir",
            str(tmp_path / name),
            "--train-start",
            "2022-12-20",
            "--train-end",
            "2023-01-12",
            "--n-clusters",
            "3",
            option,
            value,
        ], text=True, capture_output=True)
        assert result.returncode == 2
        assert message in result.stderr
