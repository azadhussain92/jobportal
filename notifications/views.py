from django.shortcuts import render
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from accounts.permissions import IsRecruiter
from .models import Notification
from django.db.models import Q
from .serializers import NotificationSerializar,MarkNotificationReadSerialization,RecruiterNotificationSerializer

# Create your views here.
class NotificationListAPIView(generics.ListAPIView):
    serializer_class = NotificationSerializar
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(
            recipint=self.request.user
        ).exclude(
            notification_type='application_received'
        ).select_related(
            'interview',
            'application',
            'application__job'
        ).order_by('-created_at')

class MarkNotificationReadAPIView(generics.UpdateAPIView):

    serializer_class = MarkNotificationReadSerialization
    permission_classes = [IsAuthenticated]

    http_method_names = ['patch', 'options', 'head']

    def get_queryset(self):
        return Notification.objects.filter(
            recipint=self.request.user
        )

class RecruiterNotificationAPIView(generics.ListAPIView):
    serializer_class = RecruiterNotificationSerializer
    permission_classes = [IsAuthenticated, IsRecruiter]

    def get_queryset(self):
        return Notification.objects.filter(
            recipint=self.request.user
        ).filter(
            Q(notification_type='application_received') |
            Q(
                interview__recruiter=self.request.user,
                notification_type__in=[
                    'interview_scheduled',
                    'interview_updated',
                    'interview_cancelled',
                    'interview_completed',
                ]
            )
        ).select_related(
            'recipint',
            'application__candidate',
            'application__job',
            'interview__application__candidate',
            'interview__application__job'
        ).order_by('-created_at')