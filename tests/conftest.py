import secrets
from pathlib import Path

import pytest

from runfettle.accounts import add_user
from runfettle.contracts import READ_TOOLS, WRITE_TOOL, spec_from
from runfettle.demo import seed
from runfettle.inference import Prediction
from runfettle.settings import Settings


class TestModel:
    __test__ = False
    fingerprint = "test-only-model"

    def check(self):
        pass

    def predict(self, spec, evidence, note, *, maximum, timeout):
        title = evidence["title"].lower() + " " + evidence["body"].lower()
        if spec.workflow == "document":
            label = (
                "invoice"
                if "invoice" in title
                else "purchase_order"
                if "purchase order" in title
                else "receipt"
            )
        elif spec.workflow == "investigation":
            label = "stock_variance"
        else:
            label = (
                "access"
                if "sign in" in title or "password" in title
                else "billing"
                if "invoice" in title or "refund" in title
                else "fulfillment"
            )
        return Prediction(label, 8)


def spec(workflow, *, write=False, **kwargs):
    return spec_from(
        {
            "workflow": workflow,
            "instruction": "Use the evidence to select its category.",
            "tools": [READ_TOOLS[workflow]] + ([WRITE_TOOL] if write else []),
            "tool_budget": 5,
            "token_budget": 130,
            "attempts": 3,
            "deadline_seconds": 480,
        }
        | kwargs
    )


@pytest.fixture
def scene(tmp_path: Path):
    settings = Settings(tmp_path)
    settings.control.migrate()
    settings.connector.migrate("connector.sql")
    with settings.connector.connect(write=True) as conn:
        seed(conn)
    password = secrets.token_urlsafe(18)
    actors = {}
    for name, role in (
        ("author", "developer"),
        ("review", "reviewer"),
        ("pilot", "operator"),
        ("super", "admin"),
    ):
        add_user(settings.control, name, role, password)
        actors[name] = {"name": name, "role": role}
    return settings, actors | {"password": password}, TestModel()
