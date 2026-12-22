# Security and limitations

Default local operation; optional API key on mutations; explicit live mode and spend/request limits; bounded tool loop; candidate size checks; basic email/token redaction; remote write opt-in and fixed repo/prompt paths. No generated code execution, automatic merging or real reference transactions.

Not a multi-tenant security boundary. Reads are unauthenticated. Do not expose publicly or submit confidential data. Prompt validation and lightweight regex redaction do not fully prevent injection or PII leakage. Request size enforcement occurs after reading the body. Budgets are per provider instance, not account-wide. Use provider-side spend controls. Remote commits are sequential and partial failures require human cleanup. No compliance certification.

Heldout IDs are excluded from optimization intake, but the public dataset is not a privileged security boundary. Do not copy heldout cases into optimization inputs.
