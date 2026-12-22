"""Combines the rules and the trained model into one answer that a person can understand."""

from .model import scam_probability
from .rules import find_reassuring, find_signals, rule_score

MODEL_LIMIT = 0.6  # wording alone can never push the score past this
REASSURING_FACTOR = 0.5
MEDIUM_FROM = 40
HIGH_FROM = 60

SUMMARIES = {
    "secret_request": "It asks for a PIN or code. Anyone who has it could take your money or your account.",
    "call_forwarding": "It asks you to dial a code that can send your calls to someone else.",
    "mistaken_transfer": "This looks like the trick where someone says they sent you money by mistake.",
    "upfront_fee": "It asks you to pay first and promises something later.",
    "account_renting": "It asks you to move other people's money through your account.",
    "guaranteed_profit": "It promises easy profit, which no honest investment can do.",
    "gift_or_customs": "This looks like the trick where you pay fees for a gift or parcel that never comes.",
    "account_threat": "It tries to scare you by saying your account or SIM will be blocked.",
    "prize": "It says you won something, which is a common way to start a scam.",
    "emergency": "It uses an accident or illness to make you send money quickly.",
}
DEFAULT_SUMMARIES = {
    "high": "Several things in this message are common in scams.",
    "medium": "Some things in this message are common in scams, so check before you act.",
    "low": "We did not find strong signs of a scam in this message.",
}
ADVICE = {
    "high": [
        "Do not send money and do not share any PIN or code.",
        "Do not reply, open a link or dial a code from the message.",
        "Contact the company or person on a number you already trust.",
        "If you already sent money or a PIN, call your mobile money provider and RIB on 166 now.",
    ],
    "medium": [
        "Stop and check before you do anything.",
        "Call the person or company on a number you already know.",
        "Check your real balance yourself. Do not trust a balance written in an SMS.",
    ],
    "low": [
        "This does not prove the message is safe. The checker can miss scams.",
        "If it asks for money or a code, check with the person first.",
    ],
}


def risk_level(score):
    if score >= HIGH_FROM:
        return "high"
    return "medium" if score >= MEDIUM_FROM else "low"


def combine(probability, rules, reassured=False):
    """Each part removes some of the 'chance that it is safe'. The score is what has been removed."""
    model_risk = MODEL_LIMIT * probability
    if reassured and rules == 0:
        model_risk *= REASSURING_FACTOR
    score = round(100 * (1 - (1 - model_risk) * (1 - rules / 100)))
    # "High risk" always needs a warning sign that we can show.
    return score if rules else min(score, HIGH_FROM - 1)


def summarise(level, signals):
    if level != "low" and signals:
        strongest = max(signals, key=lambda s: s.weight)
        if strongest.code in SUMMARIES:
            return SUMMARIES[strongest.code]
    return DEFAULT_SUMMARIES[level]


def analyse(text, model=None):
    signals = find_signals(text)
    # A warning sign cancels reassurance: scammers copy the style of real notices.
    notes = [] if signals else find_reassuring(text)
    probability = scam_probability(text, model)
    score = combine(probability, rule_score(signals), bool(notes))
    level = risk_level(score)
    return {
        "score": score,
        "level": level,
        "summary": summarise(level, signals),
        "similarity": round(100 * probability),
        "signals": [s.as_dict() for s in signals],
        "reassuring": [n.as_dict() for n in notes],
        "advice": ADVICE[level],
    }
