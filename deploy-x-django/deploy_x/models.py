from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    github_id = models.CharField(max_length=255, null=True, blank=True, unique=True)
    avatar_url = models.URLField(null=True, blank=True)
    access_token = models.CharField(max_length=255, null=True, blank=True)
    
class OTP(models.Model):
    email = models.EmailField(unique=True)
    code = models.CharField(max_length=6)
    expires_at = models.DateTimeField()
    last_sent_at = models.DateTimeField()

class TrackedRepo(models.Model):
    STATUS_CHOICES = (
        ('Exploring', 'Exploring'),
        ('Active', 'Active'),
        ('Completed', 'Completed'),
    )
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='tracked_repos')
    repo_name = models.CharField(max_length=255)
    repo_url = models.URLField()
    language = models.CharField(max_length=100, default='Unknown')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Exploring')
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

class Contribution(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='contribution')
    commits = models.IntegerField(default=0)
    pull_requests = models.IntegerField(default=0)
    issues = models.IntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

class ActivityLog(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='activity_logs')
    type = models.CharField(max_length=50) # 'Commit', 'PR', 'Issue', 'Comment'
    repo_name = models.CharField(max_length=255)
    date = models.DateTimeField()
    description = models.TextField(null=True, blank=True)
