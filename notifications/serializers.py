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
class MarkNotificationReadSerialization(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ['id', 'is_read']
        read_only_fields = ['id']
class RecruiterNotificationSerializer(serializers.ModelSerializer):
    candidate_username = serializers.SerializerMethodField()
    job_title = serializers.SerializerMethodField()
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
    def get_candidate_username(self, obj):
        if obj.application:
            return obj.application.candidate.username
        if obj.interview:
            return obj.interview.application.candidate.username
        return 'N/A'
    def get_job_title(self, obj):
        if obj.application:
            return obj.application.job.title
        if obj.interview:
            return obj.interview.application.job.title
        return 'N/A'