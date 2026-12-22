from rest_framework import serializers

from .models import Check


class MessageSerializer(serializers.Serializer):
    message = serializers.CharField(min_length=5, max_length=1000)


class SignalSerializer(serializers.Serializer):
    code = serializers.CharField()
    title = serializers.CharField()
    explanation = serializers.CharField()
    weight = serializers.IntegerField()
    strength = serializers.ChoiceField(choices=["small", "medium", "strong"])
    start = serializers.IntegerField()
    end = serializers.IntegerField()


class NoteSerializer(serializers.Serializer):
    code = serializers.CharField()
    title = serializers.CharField()
    explanation = serializers.CharField()


class ResultSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    message = serializers.CharField()
    score = serializers.IntegerField(min_value=0, max_value=100)
    level = serializers.ChoiceField(choices=Check.Level.choices)
    summary = serializers.CharField()
    similarity = serializers.IntegerField(min_value=0, max_value=100)
    reassuring = NoteSerializer(many=True)
    signals = SignalSerializer(many=True)
    advice = serializers.ListField(child=serializers.CharField())


class FeedbackSerializer(serializers.Serializer):
    feedback = serializers.ChoiceField(choices=Check.Feedback.choices)
