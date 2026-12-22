import json
from collections import Counter, defaultdict
from hashlib import sha256

from agentfix.config import ROOT
from agentfix.schemas import Case


def load_cases(split=None, agent_id=None):
    path = ROOT / "datasets" / "cases.json"
    manifest = json.loads((path.parent / "manifest.json").read_text())
    if sha256(path.read_bytes()).hexdigest() != manifest["sha256"]:
        raise ValueError("Dataset hash mismatch")
    cases = [Case.model_validate(c) for c in json.loads(path.read_text())]
    return [c for c in cases if (split is None or c.split == split) and (agent_id is None or c.agent_id == agent_id)]


def validate_dataset():
    cases = load_cases()
    assert len(cases) == 180 and len({c.id for c in cases}) == 180
    assert Counter(c.split for c in cases) == {"optimization": 60, "development": 60, "heldout": 60}
    families = defaultdict(set)
    for c in cases:
        families[c.family].add(c.split)
        assert c.expected["action"] == c.fixtures["record"]["action"]
        assert c.expected["facts"] == c.fixtures["record"]["facts"]
    assert all(len(s) == 1 for s in families.values())
    return {
        "cases": len(cases),
        "splits": dict(Counter(c.split for c in cases)),
        "categories": dict(Counter(c.category for c in cases)),
        "families": len(families),
    }
