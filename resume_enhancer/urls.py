from django.urls import path
from .views import ResumeEnhanceAPIView

urlpatterns = [
    path("enhance/",ResumeEnhanceAPIView.as_view(),name="enhance_resume"),
]