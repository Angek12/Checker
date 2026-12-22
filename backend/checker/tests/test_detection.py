import pytest

from checker.detection.engine import analyse
from checker.detection.rules import find_signals


def codes(text):
    return {s.code for s in find_signals(text)}


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Please reply with your PIN to continue", "secret_request"),
        ("Ohereza PIN yawe kugira ngo dukemure ikibazo", "secret_request"),
        ("I sent you money by mistake", "mistaken_transfer"),
        ("Nakoherereje amafaranga nibeshye", "mistaken_transfer"),
        ("Your number has won 500,000 RWF", "prize"),
        ("Konti yawe ya MoMo irafungwa uyu munsi", "account_threat"),
        ("Guaranteed profit every week", "guaranteed_profit"),
        ("Kanda *21*0700000000# wemeze yego", "call_forwarding"),
        ("Impano yawe iri muri gasutamo", "gift_or_customs"),
        ("Turi aba Irembo. Duhe kode wakiriye", "secret_request"),
    ],
)
def test_finds_warning_signs(text, expected):
    assert expected in codes(text)


@pytest.mark.parametrize(
    "text",
    [
        "Never share your PIN with anyone.",
        "Your code is 482913. Do not share this code with anyone.",
        "Ntukagire uwo uha PIN yawe cyangwa kode.",
        "Do not send money to people you do not know.",
        "Your one-time password is 0000. MTN MoMo does not recommend that you share your password.",
        "Hi mum, I arrived safely.",
    ],
)
def test_security_advice_is_not_a_warning_sign(text):
    assert codes(text) == set()


def test_negative_word_in_another_sentence_does_not_hide_a_scam():
    assert "secret_request" in codes("Do not tell anyone. Send your PIN now.")


def test_highlight_positions_match_the_original_text():
    text = "Hello \U0001f600 please send your PIN"
    signal = next(s for s in find_signals(text) if s.code == "secret_request")
    assert text[signal.start : signal.end] == "send your PIN"


def test_pin_request_is_always_high_risk():
    assert analyse("Please confirm your PIN")["level"] == "high"


class FakeModel:
    """Always gives the same probability, so we can test the scoring by itself."""

    def __init__(self, probability):
        self.probability = probability

    def predict_proba(self, texts):
        return [[1 - self.probability, self.probability] for _ in texts]


@pytest.mark.parametrize(("probability", "level"), [(0.2, "low"), (0.7, "medium"), (1.0, "medium")])
def test_model_alone_can_warn_but_not_say_high_risk(probability, level):
    result = analyse("A message with no known warning signs", FakeModel(probability))
    assert result["signals"] == []
    assert result["level"] == level


def test_real_style_payment_notice_is_reassuring():
    text = "You have received 7000 RWF from NAME. Your new balance: 9150 RWF. Financial Transaction Id: 0."
    result = analyse(text, FakeModel(0.9))
    assert result["level"] == "low"
    assert result["reassuring"][0]["code"] == "payment_notice"


def test_fake_notice_that_asks_for_money_back_is_not_reassuring():
    text = "You have received 7000 RWF. Your new balance: 9150 RWF. It was a mistake, send it back."
    result = analyse(text, FakeModel(0.5))
    assert result["reassuring"] == []
    assert result["level"] == "high"


def test_official_mtn_menu_code_is_not_a_warning_sign():
    assert codes("Kugura interineti kuri MoMo, kanda *182*2*1#") == set()


def test_summary_names_the_strongest_sign():
    assert "by mistake" in analyse("Nakoherereje amafaranga nibeshye, yohereze vuba", FakeModel(0.9))["summary"]
