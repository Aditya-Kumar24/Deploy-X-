import os
import random
from datetime import datetime, timedelta
from django.utils import timezone
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
import requests
from .models import OTP, TrackedRepo, Contribution, ActivityLog, CustomUser

def generate_otp():
    return str(random.randint(100000, 999999))

def can_request_otp(email):
    try:
        otp_record = OTP.objects.get(email=email)
        now = timezone.now()
        diff = (now - otp_record.last_sent_at).total_seconds()
        return diff >= 60
    except OTP.DoesNotExist:
        return True

def save_otp(email, code):
    now = timezone.now()
    expires_at = now + timedelta(minutes=5)
    
    otp_record, created = OTP.objects.update_or_create(
        email=email,
        defaults={'code': code, 'expires_at': expires_at, 'last_sent_at': now}
    )
    return True

def verify_otp(email, code):
    try:
        otp_record = OTP.objects.get(email=email, code=code)
        if timezone.now() > otp_record.expires_at:
            return False
        otp_record.delete()
        return True
    except OTP.DoesNotExist:
        return False

from django.core.mail import send_mail
from django.conf import settings

def send_otp_email(to_email, otp):
    subject = 'Your DeployX Verification Code'
    from_email = settings.DEFAULT_FROM_EMAIL
    
    html_content = f"""
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #e2e8f0; border-radius: 12px; background-color: #030306; color: #f8fafc;">
            <div style="text-align: center; margin-bottom: 30px;">
                <div style="display: inline-block; width: 48px; height: 48px; background-color: #10b981; border-radius: 10px; color: white; font-weight: 900; line-height: 48px; font-size: 20px;">DX</div>
                <h1 style="color: #ffffff; margin-top: 15px; font-size: 24px;">Verification Code</h1>
            </div>
            <div style="background-color: #0f172a; padding: 20px; border-radius: 8px; text-align: center; border: 1px solid rgba(255,255,255,0.05);">
                <p style="color: #94a3b8; font-size: 16px; margin-bottom: 20px;">Use the following code to sign in or complete your registration:</p>
                <div style="font-size: 36px; font-weight: 800; color: #34d399; letter-spacing: 10px; margin: 20px 0;">{otp}</div>
                <p style="color: #64748b; font-size: 12px;">This code expires in 5 minutes. If you did not request this, please ignore this email.</p>
            </div>
            <div style="text-align: center; margin-top: 30px; color: #475569; font-size: 12px;">
                © 2026 DeployX. Precision Deployment Tracking.
            </div>
        </div>
    """
    plain_message = f'Your verification code is {otp}. It will expire in 5 minutes.'
    
    try:
        # Standard Django mail sending
        print(f"DEBUG: Attempting to send email to {to_email}...")
        send_mail(
            subject,
            plain_message,
            from_email,
            [to_email],
            html_message=html_content,
            fail_silently=False,
        )
        print("DEBUG: Email sent successfully through SMTP!")
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        # Always fallback to console for local dev
        print(f"\n[DEV FALLBACK] OTP for {to_email}: {otp}\n")
        return True

def sync_github_data(user):
    if not user.access_token:
        raise Exception("User missing GitHub access token")
        
    headers = {
        'Accept': 'application/vnd.github.v3+json',
        'Authorization': f'token {user.access_token}'
    }
    
    # Fetch User Repos
    repos_res = requests.get('https://api.github.com/user/repos?type=owner&per_page=100&sort=updated', headers=headers)
    repos_res.raise_for_status()
    repos = repos_res.json()
    
    current_repo_names = [r['full_name'] for r in repos]
    
    # Remove orphans
    TrackedRepo.objects.filter(user=user).exclude(repo_name__in=current_repo_names).delete()
    
    # Upsert repos
    for r in repos:
        TrackedRepo.objects.update_or_create(
            user=user,
            repo_name=r['full_name'],
            defaults={
                'repo_url': r['html_url'],
                'language': r.get('language') or 'Unknown'
            }
        )
        
    total_commits = 0
    total_prs = 0
    total_issues = 0
    logs = []
    log_dedup_set = set()
    
    tracked_repos = TrackedRepo.objects.filter(user=user)
    
    for repo in tracked_repos:
        repo_name = repo.repo_name
        
        try:
            # Commits
            commits_url = f'https://api.github.com/repos/{repo_name}/commits?per_page=30&author={user.username}'
            commits_res = requests.get(commits_url, headers=headers)
            if commits_res.status_code == 200:
                for commit in commits_res.json():
                    commit_date = commit['commit']['author']['date']
                    dedup_key = f"commit-{commit_date}-{repo_name}"
                    if dedup_key not in log_dedup_set:
                        logs.append({
                            'type': 'Commit',
                            'repo_name': repo_name,
                            'date': commit_date,
                            'description': commit['commit']['message'].split('\n')[0]
                        })
                        log_dedup_set.add(dedup_key)
                        total_commits += 1
                        
            # Events
            events_url = f'https://api.github.com/repos/{repo_name}/events?per_page=30'
            events_res = requests.get(events_url, headers=headers)
            if events_res.status_code == 200:
                for event in events_res.json():
                    if event['actor']['login'] != user.username:
                        continue
                        
                    log_entry = None
                    if event['type'] == 'PullRequestEvent':
                        action = event['payload']['action']
                        if action in ['opened', 'closed']:
                            total_prs += 1
                            log_entry = {'type': 'PR', 'repo_name': repo_name, 'date': event['created_at'], 'description': f"{action} PR #{event['payload']['number']}"}
                    elif event['type'] == 'IssuesEvent':
                        action = event['payload']['action']
                        if action in ['opened', 'closed']:
                            total_issues += 1
                            log_entry = {'type': 'Issue', 'repo_name': repo_name, 'date': event['created_at'], 'description': f"{action} issue #{event['payload']['issue']['number']}"}
                    elif event['type'] == 'IssueCommentEvent':
                        log_entry = {'type': 'Comment', 'repo_name': repo_name, 'date': event['created_at'], 'description': 'commented on issue'}
                        
                    if log_entry:
                        dedup_key = f"event-{event['type']}-{event['created_at']}-{repo_name}"
                        if dedup_key not in log_dedup_set:
                            logs.append(log_entry)
                            log_dedup_set.add(dedup_key)
        except Exception as e:
            print(f"Skipping repo {repo_name}: {e}")
            
    # Update Contributions
    Contribution.objects.update_or_create(
        user=user,
        defaults={
            'commits': total_commits,
            'pull_requests': total_prs,
            'issues': total_issues
        }
    )
    
    # Update Activity logs
    ActivityLog.objects.filter(user=user).delete()
    logs.sort(key=lambda x: x['date'], reverse=True)
    
    log_objects = [
        ActivityLog(
            user=user,
            type=l['type'],
            repo_name=l['repo_name'],
            date=l['date'],
            description=l.get('description')
        ) for l in logs[:100]
    ]
    ActivityLog.objects.bulk_create(log_objects)
    
    return {'message': 'GitHub data synced successfully!', 'stats': {'totalCommits': total_commits, 'totalPRs': total_prs, 'totalIssues': total_issues}}
