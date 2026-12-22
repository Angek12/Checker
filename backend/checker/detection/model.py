"""The trained text model: TF-IDF features + logistic regression."""

import csv
import re
from functools import lru_cache

import joblib
from django.conf import settings
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion, Pipeline


def clean_text(text):
    """Hide exact links and numbers so the model learns wording, not amounts."""
    text = text.lower().replace("\u2019", "'")
    # The open dataset hides links and numbers as <URL>, <PHONE_NUMBER> and <NUMBER>.
    text = re.sub(
        r"<url>|(?:https?:|www\.)\S+|\b[\w-]+(?:\.[\w-]+)*\.(?:com|net|org|rw|info|top|me)\b\S*", " linktoken ", text
    )
    text = re.sub(r"<phone_number>|\+?\b(?:250|0)?7[\dx]{8}\b", " phonetoken ", text)
    text = re.sub(r"<number>", " numtoken ", text)
    text = re.sub(r"\d[\d.,]*", " numtoken ", text)
    return re.sub(r"\s+", " ", text).strip()


def build_model():
    features = FeatureUnion(
        [
            # Pieces of words cope with Kinyarwanda prefixes and spelling mistakes.
            ("letters", TfidfVectorizer(preprocessor=clean_text, analyzer="char_wb", ngram_range=(3, 5))),
            ("words", TfidfVectorizer(preprocessor=clean_text, ngram_range=(1, 2))),
        ]
    )
    return Pipeline(
        [
            ("features", features),
            (
                "classifier",
                LogisticRegression(alpha=0.2, class_weight="balanced", max_iter=1000, random_state=42),
            ),
        ]
    )


def load_messages(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def load_training_messages():
    return load_messages(settings.MESSAGES_PATH), load_messages(settings.OPEN_ENGLISH_PATH)


def fit_model(rwanda, english):
    """Train on both sets. The small Rwandan set gets the same total importance as the large one."""
    rows = rwanda + english
    boost = len(english) / len(rwanda) if english else 1
    weights = [boost] * len(rwanda) + [1.0] * len(english)
    model = build_model()
    return model.fit(
        [r["text"] for r in rows],
        [int(r["label"] == "scam") for r in rows],
        classifier__sample_weight=weights,
    )


def train_and_save(rwanda, english):
    model = fit_model(rwanda, english)
    settings.MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, settings.MODEL_PATH)
    load_model.cache_clear()
    return model


@lru_cache(maxsize=1)
def load_model():
    if not settings.MODEL_PATH.exists():
        raise RuntimeError("No trained model found. Run: python manage.py train_model")
    return joblib.load(settings.MODEL_PATH)


def scam_probability(text, model=None):
    return float((model or load_model()).predict_proba([text])[0][1])
