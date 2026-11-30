from django.urls import path
from .views import NotificationListAPIView,MarkNotificationReadAPIView,RecruiterNotificationAPIView

urlpatterns = [
    path('', NotificationListAPIView.as_view(), name='notification_list'),
    path('<int:pk>/read/', MarkNotificationReadAPIView.as_view(), name='mark_notification_read'),
    path('recruiter-notifications/', RecruiterNotificationAPIView.as_view(), name='recruiter_notifications'),
]
