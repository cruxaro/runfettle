"""Measure the genuine local model and three tool workflows."""

import argparse
import json
import platform
from pathlib import Path
from tempfile import TemporaryDirectory

from runfettle import control
from runfettle.accounts import add_user
from runfettle.contracts import READ_TOOLS, WRITE_TOOL, spec_from
from runfettle.demo import seed
from runfettle.evaluation import DATASET, evaluate
from runfettle.inference import LocalModel
from runfettle.replay import export, replay
from runfettle.settings import Settings
from runfettle.worker import step


def config(workflow):
    return spec_from(
        {
            "workflow": workflow,
            "instruction": "Use the evidence to select its category.",
            "tools": [READ_TOOLS[workflow]] + ([WRITE_TOOL] if workflow == "ticket" else []),
            "tool_budget": 5,
            "token_budget": 128,
            "attempts": 2,
            "deadline_seconds": 300,
        }
    )


def measure(model, settings):
    author = {"name": "author", "role": "developer"}
    reviewer = {"name": "review", "role": "reviewer"}
    operator = {"name": "pilot", "role": "operator"}
    settings.control.migrate()
    settings.connector.migrate("connector.sql")
    with settings.connector.connect(write=True) as conn:
        seed(conn)
    import secrets

    for actor in (author, reviewer, operator):
        add_user(settings.control, actor["name"], actor["role"], secrets.token_urlsafe(24))
    records = []
    for workflow, key, expected in (
        ("document", "DOC-216", "invoice"),
        ("investigation", "SIG-533", "stock_variance"),
        ("ticket", "TCK-304", "fulfillment"),
    ):
        spec = config(workflow)
        cases = evaluate(spec, model)
        assert all(entry["pass"] for entry in cases), cases
        with settings.control.connect(write=True) as conn:
            v = control.create_version(conn, author, workflow, spec.asdict())
            control.save_evaluation(conn, author, v, DATASET, model.fingerprint, cases)
            control.deploy(
                conn,
                reviewer,
                v,
                model=model.fingerprint,
                dataset=DATASET,
                decision="deploy",
                note="Verified real local evaluation.",
            )
            r = control.start(conn, operator, workflow, key, "", model=model.fingerprint)
        for _ in range(2):
            assert step(settings.control, settings.connector.path, model)
        if workflow == "ticket":
            with settings.control.connect(write=True) as conn:
                run = control.get_run(conn, r)
                assert run["status"] == "waiting"
                control.approve(
                    conn, reviewer, r, run["effect_id"], "allow", "Confirmed delivery issue."
                )
            assert step(settings.control, settings.connector.path, model)
        with settings.control.connect() as conn:
            receipt = replay(export(conn, r))
        assert receipt["terminal"] == "succeeded"
        assert receipt["prediction"]["label"] == expected
        records.append({"workflow": workflow, "cases": cases, "outcome": receipt})
    all_cases = [case for item in records for case in item["cases"]]
    latency = sorted(case["latency_ms"] for case in all_cases)
    return {
        "model": model.fingerprint,
        "model_alias": model.alias,
        "dataset": DATASET,
        "platform": platform.platform(),
        "verified": len(all_cases),
        "raw_label_matches": sum(case["model_label"] == case["expected"] for case in all_cases),
        "p50_ms": latency[round(0.5 * (len(latency) - 1))],
        "p95_ms": latency[round(0.95 * (len(latency) - 1))],
        "results": records,
    }


def main():
    parser = argparse.ArgumentParser()
    for field in ("endpoint", "alias", "weights", "runtime"):
        parser.add_argument(field)
    args = parser.parse_args()
    model = LocalModel(**vars(args))
    with TemporaryDirectory(prefix="runfettle-real-model-") as root:
        report = measure(model, Settings(Path(root)))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
