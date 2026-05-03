from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework import status 
from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password, check_password
import jwt
import os
import requests
import re
import base64
from django.utils import timezone

from .models import TrackedRepo, Contribution, ActivityLog
from .serializers import UserSerializer, TrackedRepoSerializer, ContributionSerializer, ActivityLogSerializer
from .services import generate_otp, can_request_otp, save_otp, verify_otp, send_otp_email, sync_github_data

User = get_user_model()
JWT_SECRET = os.getenv('JWT_SECRET', 'super_secret_jwt_key_123_prod_9988')
GITHUB_CLIENT_ID = os.getenv('GITHUB_CLIENT_ID')
GITHUB_CLIENT_SECRET = os.getenv('GITHUB_CLIENT_SECRET')

def get_tokens_for_user(user):
    payload = {'user': {'id': user.id, 'username': user.username}}
    token = jwt.encode(payload, JWT_SECRET, algorithm='HS256')
    return token

@api_view(['POST'])
@permission_classes([AllowAny])
def request_otp(request):
    email = request.data.get('email')
    if not email:
        return Response({'msg': 'Email is required'}, status=status.HTTP_400_BAD_REQUEST)
        
    if not can_request_otp(email):
        return Response({'msg': 'Please wait 1 minute before requesting a new code'}, status=status.HTTP_429_TOO_MANY_REQUESTS)
        
    otp = generate_otp()
    save_otp(email, otp)
    sent = send_otp_email(email, otp)
    
    if not sent:
        return Response({'msg': 'Failed to send OTP email'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
    return Response({'msg': 'Verification code sent to your email'})

@api_view(['POST'])
@permission_classes([AllowAny])
def register_user(request):
    username = request.data.get('username')
    email = request.data.get('email')
    password = request.data.get('password')
    otp = request.data.get('otp')
    
    if not verify_otp(email, otp):
        return Response({'msg': 'Invalid or expired verification code'}, status=status.HTTP_400_BAD_REQUEST)
        
    if User.objects.filter(email=email).exists():
        return Response({'msg': 'User already exists'}, status=status.HTTP_400_BAD_REQUEST)
        
    user = User.objects.create(
        username=username,
        email=email,
        password=make_password(password)
    )
    
    token = get_tokens_for_user(user)
    return Response({'token': token, 'user': {'id': user.id, 'username': user.username, 'email': user.email}})

@api_view(['POST'])
@permission_classes([AllowAny])
def login_with_otp(request):
    email = request.data.get('email')
    otp = request.data.get('otp')
    
    if not verify_otp(email, otp):
        return Response({'msg': 'Invalid or expired verification code'}, status=status.HTTP_400_BAD_REQUEST)
        
    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return Response({'msg': 'No user found with this email. Please register first.'}, status=status.HTTP_400_BAD_REQUEST)
        
    token = get_tokens_for_user(user)
    return Response({'token': token, 'user': {'id': user.id, 'username': user.username, 'email': user.email}})

@api_view(['POST'])
@permission_classes([AllowAny])
def login_user(request):
    email = request.data.get('email')
    password = request.data.get('password')
    
    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return Response({'msg': 'Invalid Credentials'}, status=status.HTTP_400_BAD_REQUEST)
        
    if not check_password(password, user.password):
        return Response({'msg': 'Invalid Credentials'}, status=status.HTTP_400_BAD_REQUEST)
        
    token = get_tokens_for_user(user)
    return Response({'token': token, 'user': {'id': user.id, 'username': user.username, 'email': user.email}})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user(request):
    serializer = UserSerializer(request.user)
    return Response(serializer.data)

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def repos_list(request):
    if request.method == 'GET':
        repos = TrackedRepo.objects.filter(user=request.user).order_by('-created_at')
        serializer = TrackedRepoSerializer(repos, many=True)
        return Response(serializer.data)
        
    elif request.method == 'POST':
        repo_url = request.data.get('repoUrl')
        repo_name = request.data.get('repoName')
        
        # Try to extract a better repo name from the URL
        if repo_url:
            match = re.search(r'(?:github\.com/)?([^/\s]+)/([^/\s#?]+)', repo_url)
            if match:
                repo_name = f"{match.group(1)}/{match.group(2).replace('.git', '')}"
        
        data = request.data.copy()
        data['repoName'] = repo_name
        
        serializer = TrackedRepoSerializer(data=data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def repo_detail(request, pk):
    try:
        repo = TrackedRepo.objects.get(pk=pk, user=request.user)
    except TrackedRepo.DoesNotExist:
        return Response({'msg': 'Repo not found'}, status=status.HTTP_404_NOT_FOUND)
        
    if request.method == 'PUT':
        serializer = TrackedRepoSerializer(repo, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
    elif request.method == 'DELETE':
        repo.delete()
        return Response({'msg': 'Repo removed'})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_dashboard_data(request):
    user = request.user
    
    try:
        contribution = Contribution.objects.get(user=user)
        stats = ContributionSerializer(contribution).data
    except Contribution.DoesNotExist:
        stats = {'commits': 0, 'pull_requests': 0, 'issues': 0}
        
    repos = TrackedRepo.objects.filter(user=user).order_by('-created_at')
    repos_data = TrackedRepoSerializer(repos, many=True).data
    
    logs = ActivityLog.objects.filter(user=user).order_by('-date')
    logs_data = ActivityLogSerializer(logs, many=True).data
    
    return Response({
        'user': UserSerializer(user).data,
        'stats': stats,
        'repos': repos_data,
        'recentActivity': logs_data
    })

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def sync_data(request):
    try:
        result = sync_github_data(request.user)
        return Response(result)
    except Exception as e:
        return Response({'error': 'Failed to sync', 'details': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

from django.shortcuts import redirect

@api_view(['GET'])
@permission_classes([AllowAny])
def github_login(request):
    is_prod = os.getenv('NODE_ENV') == 'production' or os.getenv('NETLIFY')
    redirect_uri = 'https://classy-cat-d46041.netlify.app/api/auth/github/callback' if is_prod else 'http://127.0.0.1:8000/api/auth/github/callback'
    github_auth_url = f"https://github.com/login/oauth/authorize?client_id={GITHUB_CLIENT_ID}&redirect_uri={redirect_uri}&scope=read:user user:email repo"
    return redirect(github_auth_url)

@api_view(['GET'])
@permission_classes([AllowAny])
def github_callback(request):
    code = request.GET.get('code')
    if not code:
        return Response('No code provided', status=status.HTTP_400_BAD_REQUEST)
        
    is_prod = os.getenv('NODE_ENV') == 'production' or os.getenv('NETLIFY')
    redirect_uri = 'https://classy-cat-d46041.netlify.app/api/auth/github/callback' if is_prod else 'http://127.0.0.1:8000/api/auth/github/callback'
    
    try:
        token_res = requests.post('https://github.com/login/oauth/access_token', data={
            'client_id': GITHUB_CLIENT_ID,
            'client_secret': GITHUB_CLIENT_SECRET,
            'code': code,
            'redirect_uri': redirect_uri
        }, headers={'Accept': 'application/json'})
        
        access_token = token_res.json().get('access_token')
        if not access_token:
            return Response('Failed to get access token', status=status.HTTP_400_BAD_REQUEST)
            
        user_res = requests.get('https://api.github.com/user', headers={'Authorization': f'token {access_token}'})
        github_user = user_res.json()
        
        github_id = str(github_user['id'])
        username = github_user['login']
        avatar_url = github_user['avatar_url']
        
        user, created = User.objects.update_or_create(
            github_id=github_id,
            defaults={
                'username': username,
                'avatar_url': avatar_url,
                'access_token': access_token
            }
        )
        
        token = get_tokens_for_user(user)
        
        frontend_url = 'https://classy-cat-d46041.netlify.app/github-auth-success' if is_prod else 'http://127.0.0.1:5174/github-auth-success'
        return redirect(f"{frontend_url}?token={token}")
        
    except Exception as e:
        return Response('Authentication failed', status=status.HTTP_500_INTERNAL_SERVER_ERROR)

import re
from django.utils.dateparse import parse_datetime

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def verify_repo(request):
    repo_url = request.data.get('repoUrl')
    
    if not repo_url:
        return Response({'exists': False, 'msg': 'No repository URL provided'}, status=status.HTTP_400_BAD_REQUEST)
        
    try:
        # Extract owner/repo from URL
        match = re.search(r'(?:github\.com/)?([^/\s]+)/([^/\s#?]+)', repo_url)
        if match:
            owner = match.group(1)
            repo = match.group(2).replace('.git', '')
        else:
            return Response({
                'exists': False,
                'msg': 'Invalid format. Use: https://github.com/owner/repo or owner/repo'
            }, status=status.HTTP_400_BAD_REQUEST)
            
        headers = {'Accept': 'application/vnd.github.v3+json'}
        if request.user.access_token:
            headers['Authorization'] = f"token {request.user.access_token}"
            
        response = requests.get(f"https://api.github.com/repos/{owner}/{repo}", headers=headers, timeout=10)
        
        if response.status_code == 404:
            return Response({
                'exists': False,
                'verified': True,
                'msg': '❌ Repository not found on GitHub. Please check the URL or name.',
                'analysis': {
                    'healthScore': 0,
                    'verdict': '🔴 Not Found — This repository does not exist on GitHub',
                }
            })
            
        response.raise_for_status()
        data = response.json()
        
        # Calculate health score
        stars = data.get('stargazers_count', 0)
        forks = data.get('forks_count', 0)
        issues = data.get('open_issues_count', 0)
        has_description = 1 if data.get('description') else 0
        has_license = 1 if data.get('license') else 0
        
        updated_at = parse_datetime(data.get('updated_at'))
        if updated_at:
            days_since_update = (timezone.now() - updated_at).days
        else:
            days_since_update = 999
            
        is_active = days_since_update < 90
        
        health_score = 0
        health_score += min(stars, 100) * 0.3
        health_score += min(forks, 50) * 0.4
        health_score += has_description * 10
        health_score += has_license * 10
        health_score += 20 if is_active else 0
        health_score += 10 if issues > 0 else 0
        health_score = min(round(health_score), 100)
        
        verdict = '🔴 Inactive — Minimal activity detected'
        if health_score >= 70: verdict = '🟢 Excellent — Healthy, active repository'
        elif health_score >= 40: verdict = '🟡 Good — Moderate activity, worth contributing to'
        elif health_score >= 15: verdict = '🟠 Fair — Low activity, review before contributing'
        
        return Response({
            'exists': True,
            'verified': True,
            'repo': {
                'name': data.get('full_name'),
                'description': data.get('description') or 'No description provided',
                'language': data.get('language') or 'Unknown',
                'stars': stars,
                'forks': forks,
                'openIssues': issues,
                'license': data.get('license', {}).get('spdx_id') if data.get('license') else 'None',
                'lastUpdated': data.get('updated_at'),
                'createdAt': data.get('created_at'),
                'htmlUrl': data.get('html_url'),
                'isArchived': data.get('archived'),
                'isFork': data.get('fork'),
                'defaultBranch': data.get('default_branch'),
                'topics': data.get('topics', []),
            },
            'analysis': {
                'healthScore': health_score,
                'verdict': verdict,
                'isActive': is_active,
                'daysSinceUpdate': days_since_update,
            }
        })
        
    except Exception as e:
        print(f"Repo verification error: {e}")
        return Response({'exists': False, 'msg': 'Failed to verify repository'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def execute_code(request):
    """Execute code using Paiza.io API."""
    language = request.data.get('language')
    code = request.data.get('code')
    
    if not language or not code:
        return Response({'error': 'Language and code are required'}, status=status.HTTP_400_BAD_REQUEST)
        
    try:
        # Map common names to Paiza.io language identifiers
        lang_map = {
            'javascript': 'javascript', 'js': 'javascript',
            'python': 'python3', 'py': 'python3',
            'typescript': 'typescript', 'ts': 'typescript',
            'java': 'java', 'c++': 'cpp', 'cpp': 'cpp',
            'c': 'c', 'c#': 'csharp', 'go': 'go'
        }
        
        paiza_lang = lang_map.get(language.lower(), language.lower())
        
        # 1. Create the runner
        params = {
            "source_code": code,
            "language": paiza_lang,
            "api_key": "guest"
        }
        
        create_res = requests.post("https://api.paiza.io/runners/create", data=params, timeout=15)
        
        if create_res.status_code != 200:
            return Response({'error': 'Runner service rejected request', 'details': create_res.text}, status=create_res.status_code)
            
        job_id = create_res.json().get('id')
        if not job_id:
            return Response({'error': 'No Job ID returned from runner', 'details': create_res.text}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
        return Response({
            'jobId': job_id,
            'status': create_res.json().get('status')
        })
        
    except Exception as e:
        return Response({'error': 'Backend error during execution', 'details': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_compile_status(request):
    """Check the status of a Paiza.io job."""
    job_id = request.query_params.get('id')
    if not job_id:
        return Response({'error': 'Job ID is required'}, status=status.HTTP_400_BAD_REQUEST)
        
    try:
        res = requests.get(
            "https://api.paiza.io/runners/get_details",
            params={"id": job_id, "api_key": "guest"},
            timeout=10
        )
        res.raise_for_status()
        details = res.json()
        
        if details.get('status') == 'completed':
            return Response({
                'completed': True,
                'run': {
                    'stdout': details.get('stdout', ''),
                    'stderr': details.get('stderr', '') or details.get('build_stderr', ''),
                    'exit_code': 0 if not details.get('stderr') else 1
                }
            })
        else:
            return Response({
                'completed': False,
                'status': details.get('status')
            })
            
    except Exception as e:
        return Response({'error': 'Failed to check status', 'details': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def push_to_github(request):
    """Push code changes to a GitHub repository."""
    repo_full_name = request.data.get('repoFullName') # e.g. "owner/repo"
    path = request.data.get('path') # e.g. "src/main.js"
    content = request.data.get('content')
    message = request.data.get('message', 'Update via DeployX Online Editor')
    branch = request.data.get('branch', 'main')
    
    if not repo_full_name or not path or content is None:
        return Response({'error': 'Repo full name, path, and content are required'}, status=status.HTTP_400_BAD_REQUEST)

    # Extract owner/repo if a URL was provided
    repo_match = re.search(r'(?:github\.com/)?([^/\s]+)/([^/\s#?]+)', repo_full_name)
    if repo_match:
        repo_full_name = f"{repo_match.group(1)}/{repo_match.group(2).replace('.git', '')}"
    elif '/' not in repo_full_name:
        # If it's a short name, try to find it in the user's tracked repos
        try:
            tracked = TrackedRepo.objects.filter(user=request.user, repo_name__icontains=repo_full_name).first()
            if tracked:
                match = re.search(r'(?:github\.com/)?([^/\s]+)/([^/\s#?]+)', tracked.repo_url)
                if match:
                    repo_full_name = f"{match.group(1)}/{match.group(2).replace('.git', '')}"
        except Exception:
            pass
        
    access_token = request.user.access_token
    if not access_token:
        return Response({'error': 'GitHub authentication required to push code'}, status=status.HTTP_401_UNAUTHORIZED)
        
    try:
        # 1. Get the current file SHA if it exists (to update)
        headers = {
            'Authorization': f'token {access_token}',
            'Accept': 'application/vnd.github.v3+json'
        }
        
        # Check if file exists to get SHA
        get_res = requests.get(
            f"https://api.github.com/repos/{repo_full_name}/contents/{path}?ref={branch}",
            headers=headers
        )
        
        sha = None
        if get_res.status_code == 200:
            sha = get_res.json().get('sha')
            
        # 2. Push the content
        encoded_content = base64.b64encode(content.encode('utf-8')).decode('utf-8')
        
        put_payload = {
            "message": message,
            "content": encoded_content,
            "branch": branch
        }
        if sha:
            put_payload["sha"] = sha
            
        put_res = requests.put(
            f"https://api.github.com/repos/{repo_full_name}/contents/{path}",
            json=put_payload,
            headers=headers
        )
        
        if put_res.status_code in [200, 201]:
            # Log the activity
            ActivityLog.objects.create(
                user=request.user,
                type='push',
                repo_name=repo_full_name,
                date=timezone.now(),
                description=f"Pushed changes to {path} via online editor"
            )
            return Response({'msg': 'Successfully pushed to GitHub', 'data': put_res.json()})
        else:
            github_error = put_res.json().get('message', 'Unknown GitHub error')
            return Response({
                'error': f'GitHub Error: {github_error}',
                'details': put_res.json()
            }, status=put_res.status_code)
            
    except Exception as e:
        print(f"GitHub push error: {e}")
        return Response({'error': 'Failed to push code', 'details': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_github_file(request):
    """Get file content from GitHub."""
    repo_full_name = request.query_params.get('repo')
    path = request.query_params.get('path')
    branch = request.query_params.get('branch', 'main')
    
    if not repo_full_name or not path:
        return Response({'error': 'Repo and path are required'}, status=status.HTTP_400_BAD_REQUEST)
        
    access_token = request.user.access_token
    headers = {'Accept': 'application/vnd.github.v3+json'}
    if access_token:
        headers['Authorization'] = f'token {access_token}'
        
    try:
        res = requests.get(
            f"https://api.github.com/repos/{repo_full_name}/contents/{path}?ref={branch}",
            headers=headers
        )
        res.raise_for_status()
        data = res.json()
        
        # GitHub content is base64 encoded
        content = base64.b64decode(data['content']).decode('utf-8')
        return Response({
            'content': content,
            'sha': data['sha'],
            'name': data['name'],
            'path': data['path']
        })
    except Exception as e:
        return Response({'error': 'Failed to fetch file', 'details': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
