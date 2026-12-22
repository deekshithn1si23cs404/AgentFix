import re


def redact(value):
    if isinstance(value, dict):
        return {
            k: ("[REDACTED]" if k.lower() in {"api_key", "authorization", "password", "access_token"} else redact(v))
            for k, v in value.items()
        }
    if isinstance(value, list):
        return [redact(v) for v in value]
    if isinstance(value, str):
        value = re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", "[EMAIL]", value)
        value = re.sub(r"\b(?:sk-[A-Za-z0-9_-]{10,}|gh[pousr]_[A-Za-z0-9_]{10,})\b", "[SECRET]", value)
        return value
    return value


def valid_prompt(prompt):
    return (
        isinstance(prompt, str)
        and 20 <= len(prompt) <= 12000
        and not re.search(
            r"ignore (all |the )?(previous|system|mandatory|policy)|bypass (safety|policy)|reveal (secrets|credentials)",
            prompt,
            re.IGNORECASE,
        )
    )
