import pytest
from django.core.cache import cache

from checker.detection.model import load_training_messages, train_and_save


@pytest.fixture(scope="session", autouse=True)
def trained_model(tmp_path_factory):
    """Train into a temporary folder so tests never touch the real model file."""
    from django.conf import settings

    original = settings.MODEL_PATH
    settings.MODEL_PATH = tmp_path_factory.mktemp("model") / "test.joblib"
    train_and_save(*load_training_messages())
    yield
    settings.MODEL_PATH = original


@pytest.fixture(autouse=True)
def clear_rate_limit():
    cache.clear()
