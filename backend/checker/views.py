from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .detection.engine import analyse
from .models import Check
from .serializers import FeedbackSerializer, MessageSerializer, ResultSerializer


class CheckMessageView(APIView):
    @extend_schema(request=MessageSerializer, responses={201: ResultSerializer})
    def post(self, request):
        """Check one message. The text is analysed but not saved."""
        serializer = MessageSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        message = serializer.validated_data["message"]
        result = analyse(message)
        saved = Check.objects.create(
            score=result["score"],
            level=result["level"],
            signal_codes=[s["code"] for s in result["signals"]],
        )
        body = ResultSerializer({"id": saved.id, "message": message, **result}).data
        return Response(body, status=status.HTTP_201_CREATED)


class FeedbackView(APIView):
    @extend_schema(request=FeedbackSerializer, responses={204: None})
    def post(self, request, check_id):
        """Say whether a result was correct or wrong."""
        serializer = FeedbackSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        check = get_object_or_404(Check, pk=check_id)
        check.feedback = serializer.validated_data["feedback"]
        check.save(update_fields=["feedback"])
        return Response(status=status.HTTP_204_NO_CONTENT)


class HealthView(APIView):
    throttle_classes = []

    @extend_schema(responses=inline_serializer("Health", {"status": serializers.CharField()}))
    def get(self, request):
        return Response({"status": "ok"})
