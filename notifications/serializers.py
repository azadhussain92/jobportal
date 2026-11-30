from rest_framework import serializers
from .models import Notification


class NotificationSerializar(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = [
            'id',
            'interview',
            'notification_type',
            'title',
            'message',
            'is_read',
            'created_at'
        ]
        read_only_fields = [
            'id',
            'interview',
            'notification_type',
            'title',
            'message',
            'created_at'
        ]

# class MarkNotificationReadSerialization(serializers.ModelSerializer):
#     class Meta:
#         model = Notification
#         fields = ['id','is_read']
#         read_only_fields = ['id']

class MarkNotificationReadSerialization(serializers.ModelSerializer):

    class Meta:
        model = Notification
        fields = ['id', 'is_read']
        read_only_fields = ['id']

class RecruiterNotificationSerializer(serializers.ModelSerializer):

    candidate_username = serializers.CharField(
        source='recipint.username',
        read_only=True
    )

    job_title = serializers.CharField(
        source='interview.application.job.title',
        read_only=True
    )

    class Meta:
        model = Notification
        fields = [
            'id',
            'candidate_username',
            'job_title',
            'notification_type',
            'title',
            'message',
            'is_read',
            'created_at',
        ]