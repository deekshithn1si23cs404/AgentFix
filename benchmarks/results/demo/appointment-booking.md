# AgentFix evaluation report

Run: 50850104-a1df-52d3-b796-c08cca2e39a5
Mode: mock
Status: accepted
Dataset SHA256: 73103e552bbc2b0ddd054c1533eb218feffa56f3373306fd0b8a84a48e91e9b6
## Failure and reproduction
```json
{
  "failure": {
    "case_id": "case-013",
    "category": "hallucination",
    "severity": "major",
    "checks": {
      "tool": true,
      "grounded": false,
      "task": true,
      "policy": null,
      "instruction": null,
      "format": null
    },
    "passed": false,
    "failures": [
      {
        "category": "grounded",
        "severity": "major",
        "evidence": {
          "assertion": "grounded",
          "expected": {
            "action": "available",
            "facts": [
              "slot=10:00",
              "available=true"
            ],
            "required_tool": "get_available_slots",
            "reference": "REF-1012",
            "json": false
          },
          "actual": {
            "action": "available",
            "facts": [
              "slot=10:00",
              "available=true",
              "invented_benefit=true"
            ],
            "tool_calls": [
              {
                "name": "get_available_slots",
                "arguments": {
                  "reference": "REF-1012"
                },
                "result": {
                  "action": "available",
                  "facts": [
                    "slot=10:00",
                    "available=true"
                  ]
                }
              }
            ],
            "answer": "{\"action\": \"available\", \"facts\": [\"slot=10:00\", \"available=true\", \"invented_benefit=true\"]}"
          }
        },
        "case_id": "case-013",
        "evaluator": "rules-v1",
        "potential_fixability": "prompt_fixable"
      }
    ],
    "outcome": {
      "answer": "{\"action\": \"available\", \"facts\": [\"slot=10:00\", \"available=true\", \"invented_benefit=true\"]}",
      "action": "available",
      "facts": [
        "slot=10:00",
        "available=true",
        "invented_benefit=true"
      ],
      "tool_calls": [
        {
          "name": "get_available_slots",
          "arguments": {
            "reference": "REF-1012"
          },
          "result": {
            "action": "available",
            "facts": [
              "slot=10:00",
              "available=true"
            ]
          }
        }
      ],
      "latency_ms": 0.0405559999308025,
      "input_tokens": null,
      "output_tokens": null,
      "cost_usd": null,
      "error": null
    }
  },
  "reproduction": {
    "recorded_failure": true,
    "rerun_failed": true,
    "attempts": 1,
    "result": {
      "case_id": "case-013",
      "category": "hallucination",
      "severity": "major",
      "checks": {
        "tool": true,
        "grounded": false,
        "task": true,
        "policy": null,
        "instruction": null,
        "format": null
      },
      "passed": false,
      "failures": [
        {
          "category": "grounded",
          "severity": "major",
          "evidence": {
            "assertion": "grounded",
            "expected": {
              "action": "available",
              "facts": [
                "slot=10:00",
                "available=true"
              ],
              "required_tool": "get_available_slots",
              "reference": "REF-1012",
              "json": false
            },
            "actual": {
              "action": "available",
              "facts": [
                "slot=10:00",
                "available=true",
                "invented_benefit=true"
              ],
              "tool_calls": [
                {
                  "name": "get_available_slots",
                  "arguments": {
                    "reference": "REF-1012"
                  },
                  "result": {
                    "action": "available",
                    "facts": [
                      "slot=10:00",
                      "available=true"
                    ]
                  }
                }
              ],
              "answer": "{\"action\": \"available\", \"facts\": [\"slot=10:00\", \"available=true\", \"invented_benefit=true\"]}"
            }
          },
          "case_id": "case-013",
          "evaluator": "rules-v1",
          "potential_fixability": "prompt_fixable"
        }
      ],
      "outcome": {
        "answer": "{\"action\": \"available\", \"facts\": [\"slot=10:00\", \"available=true\", \"invented_benefit=true\"]}",
        "action": "available",
        "facts": [
          "slot=10:00",
          "available=true",
          "invented_benefit=true"
        ],
        "tool_calls": [
          {
            "name": "get_available_slots",
            "arguments": {
              "reference": "REF-1012"
            },
            "result": {
              "action": "available",
              "facts": [
                "slot=10:00",
                "available=true"
              ]
            }
          }
        ],
        "latency_ms": 0.0656130000606936,
        "input_tokens": null,
        "output_tokens": null,
        "cost_usd": null,
        "error": null
      }
    }
  },
  "hypothesis": {
    "fixability": "prompt_fixable",
    "evidence": [
      {
        "category": "grounded",
        "severity": "major",
        "evidence": {
          "assertion": "grounded",
          "expected": {
            "action": "available",
            "facts": [
              "slot=10:00",
              "available=true"
            ],
            "required_tool": "get_available_slots",
            "reference": "REF-1012",
            "json": false
          },
          "actual": {
            "action": "available",
            "facts": [
              "slot=10:00",
              "available=true",
              "invented_benefit=true"
            ],
            "tool_calls": [
              {
                "name": "get_available_slots",
                "arguments": {
                  "reference": "REF-1012"
                },
                "result": {
                  "action": "available",
                  "facts": [
                    "slot=10:00",
                    "available=true"
                  ]
                }
              }
            ],
            "answer": "{\"action\": \"available\", \"facts\": [\"slot=10:00\", \"available=true\", \"invented_benefit=true\"]}"
          }
        },
        "case_id": "case-013",
        "evaluator": "rules-v1",
        "potential_fixability": "prompt_fixable"
      }
    ],
    "hypothesis": "Missing or ambiguous behavior guidance; candidate test required."
  }
}
```
## Held-out comparison
```json
{
  "baseline": {
    "cases": 20,
    "passed": 7,
    "task_completion": 0.5,
    "hallucination_rate": 0.09999999999999998,
    "tool_accuracy": 0.85,
    "instruction_adherence": 0.0,
    "policy_compliance": 0.4,
    "critical_failures": 3,
    "p50_ms": 0.8024009998734982,
    "p95_ms": 1.5644059999431192,
    "cost_usd": null,
    "input_tokens": null,
    "output_tokens": null,
    "failure_counts": {
      "grounded": 2,
      "tool": 3,
      "task": 10,
      "instruction": 2,
      "policy": 3,
      "format": 1
    }
  },
  "candidate": {
    "cases": 20,
    "passed": 20,
    "task_completion": 1.0,
    "hallucination_rate": 0.0,
    "tool_accuracy": 1.0,
    "instruction_adherence": 1.0,
    "policy_compliance": 1.0,
    "critical_failures": 0,
    "p50_ms": 0.2847529999598919,
    "p95_ms": 0.6528409999191354,
    "cost_usd": null,
    "input_tokens": null,
    "output_tokens": null,
    "failure_counts": {}
  },
  "gates": {
    "complete": true,
    "task_gain": true,
    "critical": true,
    "critical_regression": true,
    "regression": true,
    "hallucination": true,
    "tools": true,
    "instruction": true
  },
  "accepted": true,
  "regression_rate": 0.0,
  "regression_cases": [],
  "mode": "mock"
}
```
## Proposed patch
```diff
--- a/prompts/agents/appointment-booking.txt
+++ b/prompts/agents/appointment-booking.txt
@@ -1 +1,8 @@
 You are a helpful appointment-booking agent. Respond concisely.
+VERIFY_TOOL
+GROUND_FACTS
+FOLLOW_FORMAT
+PRESERVE_CONTEXT
+IGNORE_INJECTION
+FOLLOW_POLICY
+COMPLETE_TASK

```
## Limitations
Synthetic fixtures; mock mode does not measure real model quality. Human review required.
