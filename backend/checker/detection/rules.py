"""Warning-sign rules: readable patterns in English and Kinyarwanda.

Each rule says WHY a message looks suspicious, which the trained model cannot do.
start/end are character positions in the original message, so the page can
highlight the exact words.
"""

import re
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Signal:
    code: str
    title: str
    explanation: str
    weight: int
    start: int
    end: int

    @property
    def strength(self):
        if self.weight >= 45:
            return "strong"
        return "medium" if self.weight >= 25 else "small"

    def as_dict(self):
        return {**asdict(self), "strength": self.strength}


@dataclass(frozen=True)
class Rule:
    code: str
    title: str
    explanation: str
    weight: int
    patterns: tuple
    # True: ignore the match when it is a warning such as "never share your PIN".
    skip_if_negated: bool = False


MONEY = r"(?:\d[\d.,]*\s*(?:rwf|frw)|money|amafaranga|deposit|(?:\w+\s){0,2}fee)"

RULES = (
    Rule(
        "secret_request",
        "Asks for a PIN, password or code",
        "Real companies do not ask for your PIN or one-time code by message.",
        60,
        (
            r"\b(?:send|share|give|reply|confirm|enter|tell|read|forward|add)\b[^.!?]{0,45}"
            r"\b(?:pin|otp|password|codes?|(?:six|6) digits|secret number)\b",
            r"\b(?:ohereza|twoherereze|nyoherereza|yinyoherereze|emeza|wemeze|bwira|mbwira|tanga|uha|mpa|duhe|"
            r"andika|dusubize|nsomera|dusomere|sangiza|ushyireho)\b[^.!?]{0,45}"
            r"\b(?:pin|otp|kode|ijambo ry'ibanga|umubare w'ibanga|imibare itandatu)\b",
        ),
        skip_if_negated=True,
    ),
    Rule(
        "mistaken_transfer",
        "Says money was sent to you by mistake",
        "Check your own balance first. Scammers claim a transfer that never happened.",
        45,
        (
            r"\b(?:by mistake|mistakenly|wrongly sent)\b",
            r"\b(?:send|return)\s+(?:it\s+)?back\b|\brefund\b",
            r"\bnibeshye\b|\b(?:ya)?nsubiz[ae]\b|\b(?:uya|ya)subize\b|\byoherejwe nabi\b",
            r"\b(?:sent wrongly|to return it)\b",
        ),
    ),
    Rule(
        "upfront_fee",
        "Asks you to pay before you receive something",
        "A real prize, job or loan should not need a payment first.",
        45,
        (
            r"\b(?:pay|send|deposit)\b[^.!?]{0,30}\b(?:registration|processing|application|insurance|delivery)\b",
            r"\bpay\b[^.!?]{0,20}\d[^.!?]{0,20}\bto (?:receive|unlock|claim|get)\b",
            r"\bohereza\b[^.!?]{0,40}\b(?:gutangira|utangire|gusaba akazi|kugira ngo ubone)\b",
            r"\b(?:ishyura|wishyure)\b[^.!?]{0,40}"
            r"\b(?:kwiyandikisha|kugira ngo ubone|y'ibyangombwa|y'ubwishingizi|kuyikugezaho)",
        ),
    ),
    Rule(
        "prize",
        "Says you won something",
        "You cannot win a competition that you did not enter.",
        35,
        (
            r"\b(?:you(?: have)? won|has won|lucky winner|lottery|claim your prize)\b",
            r"\b(?:watsindiye|yatsindiye|watomboye|tombola|igihembo)\b",
        ),
    ),
    Rule(
        "account_threat",
        "Threatens to block your account or SIM",
        "Fear makes people act quickly. Contact the company on its official number.",
        40,
        (
            r"\b(?:account|sim card|wallet)\b[^.!?]{0,30}\b(?:blocked|suspended|locked|deactivated)\b",
            r"\b(?:konti|simukadi)\b[^.!?]{0,30}\b(?:irafungwa|yafunzwe|yahagaritswe|iravanwaho|igiye gufungwa)\b",
        ),
    ),
    Rule(
        "guaranteed_profit",
        "Promises quick or guaranteed profit",
        "No honest investment can guarantee a profit.",
        45,
        (
            r"\b(?:guaranteed|double your money|no risk)\b",
            r"\b(?:nta gihombo|inyungu yizewe|kuba kabiri amafaranga)\b",
        ),
    ),
    Rule(
        "call_forwarding",
        "Asks you to dial a *21* code",
        "This code can send your calls to another phone. RIB has warned people not to dial it.",
        60,
        (r"\*21[*#]",),
    ),
    Rule(
        "account_renting",
        "Wants to move money through your account",
        "This can make you part of a crime, even if you did not know.",
        45,
        (
            r"\b(?:use|rent us)\b[^.!?]{0,15}\byour\b[^.!?]{0,20}\baccount\b",
            r"\bkeep\b[^.!?]{0,20}(?:%|percent|commission)",
            r"\b(?:koresha|dukodeshe)\b[^.!?]{0,10}\bkonti yawe\b|\busigarane\b[^.!?]{0,20}(?:%|ku ijana|komisiyo)",
        ),
    ),
    Rule(
        "gift_or_customs",
        "Asks for customs or delivery money for a gift",
        "RIB has warned about strangers who promise a gift and then ask for customs fees.",
        40,
        (r"\b(?:customs|clearance)\b", r"\bgasutamo\b"),
    ),
    Rule(
        "emergency",
        "Uses an accident or illness to ask for money",
        "Call the family member, school or hospital yourself before you pay.",
        35,
        (
            r"\b(?:accident|injured|hospital|clinic|doctor)\b[^!?]{0,70}(?:\d[\d,.]*\s*(?:rwf|frw)|\bmoney\b)",
            r"\b(?:impanuka|yakomeretse|ibitaro|muganga|ivuriro)\b[^!?]{0,70}(?:\d[\d,.]*\s*(?:rwf|frw)|\bamafaranga\b)",
        ),
    ),
    Rule(
        "claims_to_be_staff",
        "Says it is from MTN, a bank or Irembo",
        "Anyone can type a company name. Contact the company on its official number.",
        20,
        (
            r"\b(?:mtn|momo|bank|irembo)\b[^.!?]{0,15}\b(?:employee|agent|support|security team)\b",
            r"\bwe are from\b|\bthis is (?:momo|mtn|the bank)\b",
            r"\b(?:umukozi wa|abakozi ba|turi aba)\b[^.!?]{0,6}\b(?:mtn|momo|banki|irembo)\b",
        ),
    ),
    Rule(
        "send_money",
        "Asks you to send money",
        "Call the person on the number you already know before sending anything.",
        25,
        (
            rf"\bsend\b[^.!?]{{0,20}}\b{MONEY}",
            rf"\b(?:ohereza|nyoherereza)\b[^.!?]{{0,20}}\b{MONEY}",
        ),
        skip_if_negated=True,
    ),
    Rule(
        "new_number",
        "Says it is someone you know on a new number",
        "Call their old number, or ask something only they would know.",
        25,
        (
            r"\b(?:my new number|using a friend'?s phone|my phone (?:broke|is broken))\b",
            r"\b(?:nimero yanjye nshya|telefone y'inshuti|telefone yanjye yapfuye)\b",
        ),
    ),
    Rule(
        "urgency",
        "Pushes you to act fast",
        "Scammers rush you so that you do not stop to check.",
        12,
        (
            r"\b(?:urgently|immediately|right now|quickly|final notice)\b",
            r"\b(?:ako kanya|nonaha|vuba)\b",
        ),
    ),
    Rule(
        "link",
        "Contains a link",
        "Do not open it. Type the official website address yourself.",
        15,
        (r"(?:https?://|www\.)\S+",),
    ),
)

COMPILED = tuple((rule, tuple(re.compile(p, re.IGNORECASE) for p in rule.patterns)) for rule in RULES)

# A negative word in the same sentence, shortly before or at the start of the match.
NEGATION = re.compile(
    r"\b(?:do not|does not|don't|never|ntuka\w*|ntuko\w*|ntimu\w*|ntugomba|ntuyi\w*)\b[^.!?,]{0,40}$", re.IGNORECASE
)


def is_negated(text, start):
    return bool(NEGATION.search(text[max(0, start - 60) : start]))


def find_signals(text):
    """Return at most one signal per rule, in the order they appear."""
    text = text.replace("\u2019", "'")  # same length, so positions stay correct
    found = []
    for rule, patterns in COMPILED:
        for pattern in patterns:
            match = next(
                (m for m in pattern.finditer(text) if not (rule.skip_if_negated and is_negated(text, m.start()))),
                None,
            )
            if match:
                found.append(Signal(rule.code, rule.title, rule.explanation, rule.weight, match.start(), match.end()))
                break
    return sorted(found, key=lambda s: s.start)


def rule_score(signals):
    return min(100, sum(s.weight for s in signals))


@dataclass(frozen=True)
class Note:
    code: str
    title: str
    explanation: str

    def as_dict(self):
        return asdict(self)


REASSURING = (
    (
        Note(
            "payment_notice",
            "Reads like a normal payment notice",
            "It does not ask you to do anything. Fake notices copy this style, so check your real balance too.",
        ),
        re.compile(
            r"new balance|financial transaction id|successfully completed|has been (?:credited|completed|reversed)|"
            r"\b(?:usigaranye|hasigayeho|umaze kugura)\b|\b(?:credited to|debited from) your account",
            re.IGNORECASE,
        ),
    ),
    (
        Note(
            "safety_advice",
            "Tells you to protect your PIN, code or money",
            "Real companies often send this kind of reminder.",
        ),
        re.compile(
            r"\b(?:never|do not|don't|not recommend)\b[^.!?]{0,45}\b(?:share|tell|give|send|expose)\b|"
            r"\bntu(?:yi|wu|ka|ko)\w+",
            re.IGNORECASE,
        ),
    ),
)


def find_reassuring(text):
    text = text.replace("\u2019", "'")
    return [note for note, pattern in REASSURING if pattern.search(text)]
