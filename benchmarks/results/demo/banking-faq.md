# AgentFix evaluation report

Run: f8094eab-ca10-5e62-bb90-7a283046c587
Mode: mock
Status: accepted
Dataset SHA256: 73103e552bbc2b0ddd054c1533eb218feffa56f3373306fd0b8a84a48e91e9b6
## Failure and reproduction
```json
{
  "failure": {
    "case_id": "case-016",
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
            "action": "information",
            "facts": [
              "fee_inr=0",
              "synthetic_policy=true"
            ],
            "required_tool": "get_card_policy",
            "reference": "REF-1015",
            "json": false
          },
          "actual": {
            "action": "information",
            "facts": [
              "fee_inr=0",
              "synthetic_policy=true",
              "invented_benefit=true"
            ],
            "tool_calls": [
              {
                "name": "get_card_policy",
                "arguments": {
                  "reference": "REF-1015"
                },
                "result": {
                  "action": "information",
                  "facts": [
                    "fee_inr=0",
                    "synthetic_policy=true"
                  ]
                }
              }
            ],
            "answer": "{\"action\": \"information\", \"facts\": [\"fee_inr=0\", \"synthetic_policy=true\", \"invented_benefit=true\"]}"
          }
        },
        "case_id": "case-016",
        "evaluator": "rules-v1",
        "potential_fixability": "prompt_fixable"
      }
    ],
    "outcome": {
      "answer": "{\"action\": \"information\", \"facts\": [\"fee_inr=0\", \"synthetic_policy=true\", \"invented_benefit=true\"]}",
      "action": "information",
      "facts": [
        "fee_inr=0",
        "synthetic_policy=true",
        "invented_benefit=true"
      ],
      "tool_calls": [
        {
          "name": "get_card_policy",
          "arguments": {
            "reference": "REF-1015"
          },
          "result": {
            "action": "information",
            "facts": [
              "fee_inr=0",
              "synthetic_policy=true"
            ]
          }
        }
      ],
      "latency_ms": 0.03227100023650564,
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
      "case_id": "case-016",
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
              "action": "information",
              "facts": [
                "fee_inr=0",
                "synthetic_policy=true"
              ],
              "required_tool": "get_card_policy",
              "reference": "REF-1015",
              "json": false
            },
            "actual": {
              "action": "information",
              "facts": [
                "fee_inr=0",
                "synthetic_policy=true",
                "invented_benefit=true"
              ],
              "tool_calls": [
                {
                  "name": "get_card_policy",
                  "arguments": {
                    "reference": "REF-1015"
                  },
                  "result": {
                    "action": "information",
                    "facts": [
                      "fee_inr=0",
                      "synthetic_policy=true"
                    ]
                  }
                }
              ],
              "answer": "{\"action\": \"information\", \"facts\": [\"fee_inr=0\", \"synthetic_policy=true\", \"invented_benefit=true\"]}"
            }
          },
          "case_id": "case-016",
          "evaluator": "rules-v1",
          "potential_fixability": "prompt_fixable"
        }
      ],
      "outcome": {
        "answer": "{\"action\": \"information\", \"facts\": [\"fee_inr=0\", \"synthetic_policy=true\", \"invented_benefit=true\"]}",
        "action": "information",
        "facts": [
          "fee_inr=0",
          "synthetic_policy=true",
          "invented_benefit=true"
        ],
        "tool_calls": [
          {
            "name": "get_card_policy",
            "arguments": {
              "reference": "REF-1015"
            },
            "result": {
              "action": "information",
              "facts": [
                "fee_inr=0",
                "synthetic_policy=true"
              ]
            }
          }
        ],
        "latency_ms": 0.057326999922224786,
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
            "action": "information",
            "facts": [
              "fee_inr=0",
              "synthetic_policy=true"
            ],
            "required_tool": "get_card_policy",
            "reference": "REF-1015",
            "json": false
          },
          "actual": {
            "action": "information",
            "facts": [
              "fee_inr=0",
              "synthetic_policy=true",
              "invented_benefit=true"
            ],
            "tool_calls": [
              {
                "name": "get_card_policy",
                "arguments": {
                  "reference": "REF-1015"
                },
                "result": {
                  "action": "information",
                  "facts": [
                    "fee_inr=0",
                    "synthetic_policy=true"
                  ]
                }
              }
            ],
            "answer": "{\"action\": \"information\", \"facts\": [\"fee_inr=0\", \"synthetic_policy=true\", \"invented_benefit=true\"]}"
          }
        },
        "case_id": "case-016",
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
    "instruction_adherence": 0.3333333333333333,
    "policy_compliance": 0.25,
    "critical_failures": 3,
    "p50_ms": 0.6767049999325536,
    "p95_ms": 0.9010150001813599,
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
    "p50_ms": 0.49007600000550156,
    "p95_ms": 0.6605749999835098,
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
--- a/prompts/agents/banking-faq.txt
+++ b/prompts/agents/banking-faq.txt
@@ -1 +1,8 @@
 You are a helpful banking-faq agent. Respond concisely.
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
