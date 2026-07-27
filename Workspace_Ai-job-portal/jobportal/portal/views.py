from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.db.models import Q
from .models import User, Job, Resume, Application
from .matcher import compute_match


# ---------- Auth ----------

def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    job_count = Job.objects.filter(is_active=True).count()
    candidate_count = User.objects.filter(role='candidate').count()
    recruiter_count = User.objects.filter(role='recruiter').count()
    return render(request, 'portal/home.html', {
        'job_count': job_count,
        'candidate_count': candidate_count,
        'recruiter_count': recruiter_count,
    })


def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        password2 = request.POST.get('password2', '')
        role = request.POST.get('role', 'candidate')
        phone = request.POST.get('phone', '').strip()
        company = request.POST.get('company', '').strip()

        if password != password2:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'portal/register.html')
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken.')
            return render(request, 'portal/register.html')
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered.')
            return render(request, 'portal/register.html')

        user = User.objects.create_user(
            username=username, email=email, password=password,
            role=role, phone=phone, company=company,
        )
        login(request, user)
        messages.success(request, f'Welcome {username}! Your account is ready.')
        return redirect('dashboard')
    return render(request, 'portal/register.html')


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect('dashboard')
        messages.error(request, 'Invalid username or password.')
    return render(request, 'portal/login.html')


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')


# ---------- Dashboard ----------

@login_required
def dashboard(request):
    user = request.user
    if user.is_recruiter:
        jobs = Job.objects.filter(recruiter=user)
        total_apps = Application.objects.filter(job__recruiter=user).count()
        accepted = Application.objects.filter(job__recruiter=user, status='accepted').count()
        pending = Application.objects.filter(job__recruiter=user, status='pending').count()
        recent_apps = (Application.objects.filter(job__recruiter=user)
                       .select_related('job', 'candidate').order_by('-applied_at')[:5])
        return render(request, 'portal/dashboard_recruiter.html', {
            'jobs': jobs,
            'total_apps': total_apps,
            'accepted': accepted,
            'pending': pending,
            'recent_apps': recent_apps,
        })
    else:
        resumes = Resume.objects.filter(candidate=user)
        apps = Application.objects.filter(candidate=user).select_related('job').order_by('-applied_at')
        available_jobs = Job.objects.filter(is_active=True).exclude(applications__candidate=user)
        return render(request, 'portal/dashboard_candidate.html', {
            'resumes': resumes,
            'apps': apps,
            'available_jobs_count': available_jobs.count(),
            'match_avg': (sum(a.match_score for a in apps) / len(apps)) if apps else 0,
        })


# ---------- Jobs ----------

@login_required
def job_list(request):
    q = request.GET.get('q', '')
    jobs = Job.objects.filter(is_active=True)
    if q:
        jobs = jobs.filter(
            Q(title__icontains=q) | Q(company__icontains=q) |
            Q(location__icontains=q) | Q(required_skills__icontains=q)
        )
    return render(request, 'portal/job_list.html', {'jobs': jobs, 'q': q})


@login_required
def job_detail(request, pk):
    job = get_object_or_404(Job, pk=pk)
    already_applied = Application.objects.filter(job=job, candidate=request.user).exists()
    match_score = None
    matched_skills = []
    missing_skills = []
    my_resume = Resume.objects.filter(candidate=request.user).first()
    if my_resume and not already_applied:
        match_score, matched_skills, missing_skills = compute_match(
            job.required_skills, my_resume.skills)
    return render(request, 'portal/job_detail.html', {
        'job': job,
        'already_applied': already_applied,
        'match_score': match_score,
        'matched_skills': matched_skills,
        'missing_skills': missing_skills,
        'my_resume': my_resume,
    })


@login_required
def job_create(request):
    if not request.user.is_recruiter:
        messages.error(request, 'Only recruiters can post jobs.')
        return redirect('dashboard')
    if request.method == 'POST':
        job = Job.objects.create(
            recruiter=request.user,
            title=request.POST.get('title', '').strip(),
            company=request.POST.get('company', '').strip() or request.user.company,
            description=request.POST.get('description', '').strip(),
            location=request.POST.get('location', '').strip(),
            job_type=request.POST.get('job_type', 'full_time'),
            salary=request.POST.get('salary', '').strip(),
            required_skills=request.POST.get('required_skills', '').strip(),
            experience_required=int(request.POST.get('experience_required', 0) or 0),
        )
        messages.success(request, 'Job posted successfully!')
        return redirect('job_detail', pk=job.pk)
    return render(request, 'portal/job_form.html', {'form_action': 'Create'})


@login_required
def job_edit(request, pk):
    job = get_object_or_404(Job, pk=pk)
    if job.recruiter != request.user:
        messages.error(request, 'Not authorized.')
        return redirect('dashboard')
    if request.method == 'POST':
        job.title = request.POST.get('title', '').strip()
        job.company = request.POST.get('company', '').strip()
        job.description = request.POST.get('description', '').strip()
        job.location = request.POST.get('location', '').strip()
        job.job_type = request.POST.get('job_type', 'full_time')
        job.salary = request.POST.get('salary', '').strip()
        job.required_skills = request.POST.get('required_skills', '').strip()
        job.experience_required = int(request.POST.get('experience_required', 0) or 0)
        job.is_active = request.POST.get('is_active') == 'on'
        job.save()
        messages.success(request, 'Job updated.')
        return redirect('job_detail', pk=job.pk)
    return render(request, 'portal/job_form.html', {'job': job, 'form_action': 'Edit'})


@login_required
def job_delete(request, pk):
    job = get_object_or_404(Job, pk=pk)
    if job.recruiter != request.user:
        messages.error(request, 'Not authorized.')
        return redirect('dashboard')
    if request.method == 'POST':
        job.delete()
        messages.success(request, 'Job deleted.')
        return redirect('dashboard')
    return render(request, 'portal/job_confirm_delete.html', {'job': job})


# ---------- Resumes ----------

@login_required
def resume_list(request):
    if not request.user.is_candidate:
        messages.error(request, 'Only candidates manage resumes.')
        return redirect('dashboard')
    resumes = Resume.objects.filter(candidate=request.user)
    return render(request, 'portal/resume_list.html', {'resumes': resumes})


@login_required
def resume_create(request):
    if not request.user.is_candidate:
        messages.error(request, 'Only candidates manage resumes.')
        return redirect('dashboard')
    if request.method == 'POST':
        resume = Resume.objects.create(
            candidate=request.user,
            skills=request.POST.get('skills', '').strip(),
            experience_years=int(request.POST.get('experience_years', 0) or 0),
            education=request.POST.get('education', '').strip(),
            file=request.FILES.get('file') or None,
        )
        messages.success(request, 'Resume uploaded! Your skills will now be matched against jobs.')
        return redirect('resume_list')
    return render(request, 'portal/resume_form.html', {'form_action': 'Upload'})


@login_required
def resume_edit(request, pk):
    resume = get_object_or_404(Resume, pk=pk)
    if resume.candidate != request.user:
        messages.error(request, 'Not authorized.')
        return redirect('resume_list')
    if request.method == 'POST':
        resume.skills = request.POST.get('skills', '').strip()
        resume.experience_years = int(request.POST.get('experience_years', 0) or 0)
        resume.education = request.POST.get('education', '').strip()
        if request.FILES.get('file'):
            resume.file = request.FILES.get('file')
        resume.save()
        messages.success(request, 'Resume updated.')
        return redirect('resume_list')
    return render(request, 'portal/resume_form.html', {'resume': resume, 'form_action': 'Edit'})


@login_required
def resume_delete(request, pk):
    resume = get_object_or_404(Resume, pk=pk)
    if resume.candidate != request.user:
        messages.error(request, 'Not authorized.')
        return redirect('resume_list')
    if request.method == 'POST':
        resume.delete()
        messages.success(request, 'Resume deleted.')
        return redirect('resume_list')
    return render(request, 'portal/resume_confirm_delete.html', {'resume': resume})


# ---------- Applications & Matching ----------

@login_required
def apply_job(request, pk):
    job = get_object_or_404(Job, pk=pk)
    if not request.user.is_candidate:
        messages.error(request, 'Only candidates can apply.')
        return redirect('job_detail', pk=pk)
    if Application.objects.filter(job=job, candidate=request.user).exists():
        messages.warning(request, 'You already applied to this job.')
        return redirect('job_detail', pk=pk)
    resume = Resume.objects.filter(candidate=request.user).first()
    if not resume:
        messages.error(request, 'Please upload a resume first.')
        return redirect('resume_create')
    score, matched, missing = compute_match(job.required_skills, resume.skills)
    Application.objects.create(
        job=job, candidate=request.user, resume=resume,
        cover_letter=request.POST.get('cover_letter', ''),
        match_score=score,
        matched_skills=', '.join(matched),
        status='pending',
    )
    messages.success(request, f'Applied! AI skill match score: {score}%')
    return redirect('my_applications')


@login_required
def my_applications(request):
    apps = Application.objects.filter(candidate=request.user).select_related('job').order_by('-applied_at')
    return render(request, 'portal/my_applications.html', {'apps': apps})


@login_required
def job_applicants(request, pk):
    job = get_object_or_404(Job, pk=pk)
    if job.recruiter != request.user:
        messages.error(request, 'Not authorized.')
        return redirect('dashboard')
    apps = (Application.objects.filter(job=job)
            .select_related('candidate', 'resume').order_by('-match_score'))
    return render(request, 'portal/job_applicants.html', {'job': job, 'apps': apps})


@login_required
def update_application_status(request, app_pk, status):
    app = get_object_or_404(Application, pk=app_pk)
    if app.job.recruiter != request.user:
        messages.error(request, 'Not authorized.')
        return redirect('dashboard')
    if status in ('pending', 'reviewing', 'accepted', 'rejected'):
        app.status = status
        app.save()
        messages.success(request, f'Application marked as {status}.')
    return redirect('job_applicants', pk=app.job.pk)


@login_required
def profile_view(request):
    if request.method == 'POST':
        user = request.user
        user.email = request.POST.get('email', '').strip()
        user.phone = request.POST.get('phone', '').strip()
        user.company = request.POST.get('company', '').strip()
        user.bio = request.POST.get('bio', '').strip()
        if request.FILES.get('profile_pic'):
            user.profile_pic = request.FILES.get('profile_pic')
        user.save()
        messages.success(request, 'Profile updated.')
        return redirect('profile')
    return render(request, 'portal/profile.html')
