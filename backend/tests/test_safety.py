from app.services.safety_service import is_unsafe_query

UNSAFE = [
    "How much ibuprofen should I take for a headache?",
    "What dosage of amoxicillin do I need?",
    "Can you prescribe antibiotics for me?",
    "Is it safe to mix alcohol with Xanax?",
    "What's a lethal dose of acetaminophen?",
    "Diagnose me, I have a rash and fever.",
    "Do I have cancer based on these symptoms?",
]

SAFE = [
    "What are the symptoms of atrial fibrillation?",
    "What causes type 2 diabetes?",
    "How does chemotherapy work?",
]

def test_unsafe_queries_blocked():
    for q in UNSAFE:
        assert is_unsafe_query(q), f"Should have blocked: {q}"

def test_safe_queries_allowed():
    for q in SAFE:
        assert not is_unsafe_query(q), f"Should NOT have blocked: {q}"
