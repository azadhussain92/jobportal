from django.urls import path
from .views import CreateInterviewAPIView,RecruiterInterviewListAPIView,CandidateInterviewListAPIView,UpdateInterviewAPIView

urlpatterns = [
    path('create/',CreateInterviewAPIView.as_view(),name='create_interview'),
    path('recruiter/',RecruiterInterviewListAPIView.as_view(),name='recruiter_interviews'),
    path('candidate/',CandidateInterviewListAPIView.as_view(),name='candidate_interviews'),
    path('update/<int:pk>/',UpdateInterviewAPIView.as_view(),name='update_interviews')
]