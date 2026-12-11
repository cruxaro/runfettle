from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from .contracts import (
    READ_TOOLS,
    Conflict,
    Forbidden,
    Invalid,
    ServiceUnavailable,
    authorize_tool,
    digest,
    investigation_label,
)
from .db import Database
from .demo import METRICS, VALIDATION_OBJECTS, facts_for
from .extract import document_fields
from .mcp_client import invoke

DATASET = (
    "holdout-v1-"
    + digest(
        [VALIDATION_OBJECTS, {key: value for key, value in METRICS.items() if key.startswith("H-")}]
    )[:12]
)


def evaluate(spec, model):
    model.check()
    results = []
    tool = READ_TOOLS[spec.workflow]
    authorize_tool(spec, tool)
    items = VALIDATION_OBJECTS[spec.workflow]
    with TemporaryDirectory(prefix="runfettle-evaluation-") as folder:
        db = Database(Path(folder) / "eval.sqlite")
        db.migrate("connector.sql")
        with db.connect(write=True) as conn:
            conn.executemany(
                "INSERT INTO objects VALUES (?,?,?,?,1,NULL,?)",
                [
                    (key, spec.workflow, title, body, facts_for(key))
                    for key, title, body, _ in items
                ],
            )
        for key, _title, _body, expected in items:
            start = perf_counter()
            actual, raw_label, tokens, error, valid = None, None, None, None, False
            try:
                evidence = invoke(db.path, tool, {"key": key}, timeout=5)
                prediction = model.predict(
                    spec, evidence, "", maximum=min(64, spec.token_budget), timeout=12
                )
                raw_label, tokens = prediction.label, prediction.tokens
                actual = (
                    investigation_label(raw_label, evidence["facts"])
                    if spec.workflow == "investigation"
                    else raw_label
                )
                valid = actual == expected
                if valid and spec.workflow == "document":
                    valid = not document_fields(actual, evidence["body"])["review_required"]
            except (Invalid, Conflict, Forbidden, ServiceUnavailable) as exc:
                error = str(exc)
            results.append(
                {
                    "object": key,
                    "expected": expected,
                    "actual": actual,
                    "model_label": raw_label,
                    "tokens": tokens,
                    "pass": valid,
                    "error": error,
                    "latency_ms": round((perf_counter() - start) * 1000, 2),
                }
            )
    return results
