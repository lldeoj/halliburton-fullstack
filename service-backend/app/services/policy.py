import json
from pathlib import Path

POLICY_PATH = Path(__file__).resolve().parents[2] / 'policy.json'


def load_policy():
    if not POLICY_PATH.exists():
        print(f"Policy file {POLICY_PATH} not found. Using default policy.")
        return {
            "minApprovals": 1,
            "minScore": 70,
            "freezeWindows": [
                {
                    "env": "PROD",
                    "start": "22:00",
                    "end": "23:59",
                }
            ],
            "timezone": "America/Sao_Paulo",
        }

    with POLICY_PATH.open('r', encoding='utf-8') as handle:
        print(f"Loaded policy from {POLICY_PATH}")
        return json.load(handle)


POLICY = load_policy()
