import uuid

from django.db import models


class Check(models.Model):
    """One result. The message itself is never stored, to protect people's privacy."""

    class Level(models.TextChoices):
        LOW = "low"
        MEDIUM = "medium"
        HIGH = "high"

    class Feedback(models.TextChoices):
        CORRECT = "correct"
        WRONG = "wrong"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    score = models.PositiveSmallIntegerField()
    level = models.CharField(max_length=6, choices=Level.choices)
    signal_codes = models.JSONField(default=list)
    feedback = models.CharField(max_length=7, choices=Feedback.choices, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.level} ({self.score})"
