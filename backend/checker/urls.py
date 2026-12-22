from django.urls import path

from .views import CheckMessageView, FeedbackView, HealthView

urlpatterns = [
    path("checks/", CheckMessageView.as_view(), name="check-message"),
    path("checks/<uuid:check_id>/feedback/", FeedbackView.as_view(), name="check-feedback"),
    path("health/", HealthView.as_view(), name="health"),
]
