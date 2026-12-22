from django.conf import settings
from django.core.management.base import BaseCommand

from checker.detection.model import load_training_messages, train_and_save


class Command(BaseCommand):
    help = "Train the scam model on data/messages.csv and save it."

    def handle(self, *args, **options):
        rwanda, english = load_training_messages()
        train_and_save(rwanda, english)
        self.stdout.write(
            self.style.SUCCESS(f"Trained on {len(rwanda) + len(english)} messages: {settings.MODEL_PATH}")
        )
