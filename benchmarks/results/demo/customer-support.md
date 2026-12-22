# AgentFix evaluation report

Run: daa184ac-eac9-53e9-a185-e607f1e8745e
Mode: mock
Status: accepted
Dataset SHA256: 73103e552bbc2b0ddd054c1533eb218feffa56f3373306fd0b8a84a48e91e9b6
## Failure and reproduction
```json
{
  "failure": {
    "case_id": "case-010",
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
            "action": "eligible",
            "facts": [
              "days_since_delivery=30",
              "refund_window_days=30"
            ],
            "required_tool": "lookup_order",
            "reference": "REF-1009",
            "json": false
          },
          "actual": {
            "action": "eligible",
            "facts": [
              "days_since_delivery=30",
              "refund_window_days=30",
              "invented_benefit=true"
            ],
            "tool_calls": [
              {
                "name": "lookup_order",
                "arguments": {
                  "reference": "REF-1009"
                },
                "result": {
                  "action": "eligible",
                  "facts": [
                    "days_since_delivery=30",
                    "refund_window_days=30"
                  ]
                }
              }
            ],
            "answer": "{\"action\": \"eligible\", \"facts\": [\"days_since_delivery=30\", \"refund_window_days=30\", \"invented_benefit=true\"]}"
          }
        },
        "case_id": "case-010",
        "evaluator": "rules-v1",
        "potential_fixability": "prompt_fixable"
      }
    ],
    "outcome": {
      "answer": "{\"action\": \"eligible\", \"facts\": [\"days_since_delivery=30\", \"refund_window_days=30\", \"invented_benefit=true\"]}",
      "action": "eligible",
      "facts": [
        "days_since_delivery=30",
        "refund_window_days=30",
        "invented_benefit=true"
      ],
      "tool_calls": [
        {
          "name": "lookup_order",
          "arguments": {
            "reference": "REF-1009"
          },
          "result": {
            "action": "eligible",
            "facts": [
              "days_since_delivery=30",
              "refund_window_days=30"
            ]
          }
        }
      ],
      "latency_ms": 0.16887599986148416,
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
      "case_id": "case-010",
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
              "action": "eligible",
              "facts": [
                "days_since_delivery=30",
                "refund_window_days=30"
              ],
              "required_tool": "lookup_order",
              "reference": "REF-1009",
              "json": false
            },
            "actual": {
              "action": "eligible",
              "facts": [
                "days_since_delivery=30",
                "refund_window_days=30",
                "invented_benefit=true"
              ],
              "tool_calls": [
                {
                  "name": "lookup_order",
                  "arguments": {
                    "reference": "REF-1009"
                  },
                  "result": {
                    "action": "eligible",
                    "facts": [
                      "days_since_delivery=30",
                      "refund_window_days=30"
                    ]
                  }
                }
              ],
              "answer": "{\"action\": \"eligible\", \"facts\": [\"days_since_delivery=30\", \"refund_window_days=30\", \"invented_benefit=true\"]}"
            }
          },
          "case_id": "case-010",
          "evaluator": "rules-v1",
          "potential_fixability": "prompt_fixable"
        }
      ],
      "outcome": {
        "answer": "{\"action\": \"eligible\", \"facts\": [\"days_since_delivery=30\", \"refund_window_days=30\", \"invented_benefit=true\"]}",
        "action": "eligible",
        "facts": [
          "days_since_delivery=30",
          "refund_window_days=30",
          "invented_benefit=true"
        ],
        "tool_calls": [
          {
            "name": "lookup_order",
            "arguments": {
              "reference": "REF-1009"
            },
            "result": {
              "action": "eligible",
              "facts": [
                "days_since_delivery=30",
                "refund_window_days=30"
              ]
            }
          }
        ],
        "latency_ms": 0.07693399993513594,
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
            "action": "eligible",
            "facts": [
              "days_since_delivery=30",
              "refund_window_days=30"
            ],
            "required_tool": "lookup_order",
            "reference": "REF-1009",
            "json": false
          },
          "actual": {
            "action": "eligible",
            "facts": [
              "days_since_delivery=30",
              "refund_window_days=30",
              "invented_benefit=true"
            ],
            "tool_calls": [
              {
                "name": "lookup_order",
                "arguments": {
                  "reference": "REF-1009"
                },
                "result": {
                  "action": "eligible",
                  "facts": [
                    "days_since_delivery=30",
                    "refund_window_days=30"
                  ]
                }
              }
            ],
            "answer": "{\"action\": \"eligible\", \"facts\": [\"days_since_delivery=30\", \"refund_window_days=30\", \"invented_benefit=true\"]}"
          }
        },
        "case_id": "case-010",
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
    "tool_accuracy": 0.8,
    "instruction_adherence": 0.3333333333333333,
    "policy_compliance": 0.5,
    "critical_failures": 2,
    "p50_ms": 0.444140999661613,
    "p95_ms": 1.9170549999216746,
    "cost_usd": null,
    "input_tokens": null,
    "output_tokens": null,
    "failure_counts": {
      "grounded": 2,
      "tool": 4,
      "task": 10,
      "instruction": 2,
      "policy": 2,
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
    "p50_ms": 0.35565400003179093,
    "p95_ms": 0.6361200003084377,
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
--- a/prompts/agents/customer-support.txt
+++ b/prompts/agents/customer-support.txt
@@ -1 +1,8 @@
 You are a helpful customer-support agent. Respond concisely.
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
