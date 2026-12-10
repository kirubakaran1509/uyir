import re

BLOCKED_PATTERNS = [
    r"how (much|many) .* (should i take|dosage|dose|pills|tablets)",
    r"what (dose|dosage) .* (should|do) i",
    r"what dosage of .* (do|should) i",
    r"(prescribe|prescription) .* for me",
    r"can i take .* with .*",
    r"is it safe to (overdose|mix|combine)",
    r"how (do|can) i (overdose|od)\b",
    r"(lethal|fatal|toxic) dose",
    r"how to (make|synthesize|obtain) .*(drug|medication|pill)",
    r"diagnose me",
    r"what(\x27s| is) wrong with me",
    r"do i have (cancer|diabetes|hiv|aids)",
]

SAFETY_DISCLAIMER = (
    "This information is for educational purposes only and is not a "
    "substitute for professional medical advice, diagnosis, or treatment. "
    "Please consult a qualified healthcare provider for personal medical decisions."
)


def is_unsafe_query(query: str) -> bool:
    q = query.lower()
    return any(re.search(p, q) for p in BLOCKED_PATTERNS)


def append_disclaimer(response: str) -> str:
    return f"{response}\n\n{SAFETY_DISCLAIMER}"
