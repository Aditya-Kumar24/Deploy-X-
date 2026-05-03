from rest_framework import serializers
from .models import CustomUser, TrackedRepo, Contribution, ActivityLog

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['id', 'username', 'email', 'avatar_url', 'github_id']

class TrackedRepoSerializer(serializers.ModelSerializer):
    _id = serializers.IntegerField(source='id', read_only=True)
    repoName = serializers.CharField(source='repo_name')
    repoUrl = serializers.URLField(source='repo_url')
    createdAt = serializers.DateTimeField(source='created_at', read_only=True)
    
    class Meta:
        model = TrackedRepo
        fields = ['_id', 'user', 'repoName', 'repoUrl', 'language', 'status', 'notes', 'createdAt']
        read_only_fields = ['user']

class ContributionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Contribution
        fields = ['commits', 'pull_requests', 'issues']

class ActivityLogSerializer(serializers.ModelSerializer):
    repoName = serializers.CharField(source='repo_name')
    class Meta:
        model = ActivityLog
        fields = ['type', 'repoName', 'date', 'description']
