"""
Seed demo data: one recruiter, one candidate, sample jobs, a resume,
and an application with computed AI match score.
"""
import os
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from portal.models import Job, Resume, Application
from portal.matcher import compute_match

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed demo recruiter, candidate, jobs, resume, and an application.'

    def handle(self, *args, **options):
        if User.objects.filter(username='recruiter1').exists():
            self.stdout.write(self.style.WARNING('Demo data already exists. Skipping.'))
            return

        recruiter = User.objects.create_user(
            username='recruiter1', email='recruiter1@demo.com',
            password='demo1234', role='recruiter', company='TechNova Inc.',
            phone='555-0100',
        )

        candidate = User.objects.create_user(
            username='candidate1', email='candidate1@demo.com',
            password='demo1234', role='candidate', phone='555-0200',
        )

        jobs = [
            Job.objects.create(
                recruiter=recruiter, title='Django Backend Developer',
                company='TechNova Inc.',
                description='Build and maintain scalable web applications using Django. Work on REST APIs, database design, and integrations with third-party services.',
                location='Remote', job_type='remote',
                salary='$90,000 - $120,000',
                required_skills='Python, Django, SQL, REST API, JavaScript, Git',
                experience_required=2,
            ),
            Job.objects.create(
                recruiter=recruiter, title='Frontend React Engineer',
                company='TechNova Inc.',
                description='Create beautiful, responsive UIs with React. Collaborate with designers and backend engineers to ship features.',
                location='Bengaluru, India', job_type='full_time',
                salary='$70,000 - $95,000',
                required_skills='JavaScript, React, HTML, CSS, TypeScript',
                experience_required=1,
            ),
            Job.objects.create(
                recruiter=recruiter, title='Machine Learning Intern',
                company='TechNova Inc.',
                description='Join our AI team to build models, clean datasets, and deploy ML pipelines.',
                location='Remote', job_type='internship',
                salary='$2,000 / month',
                required_skills='Python, Machine Learning, Pandas, NumPy, SQL',
                experience_required=0,
            ),
        ]

        resume = Resume.objects.create(
            candidate=candidate,
            skills='Python, Django, SQL, REST API, JavaScript, HTML, CSS, Git, Pandas',
            experience_years=2,
            education='B.Tech in Computer Science',
        )

        # Auto-apply candidate to the first job to demonstrate matching
        job = jobs[0]
        score, matched, missing = compute_match(job.required_skills, resume.skills)
        Application.objects.create(
            job=job, candidate=candidate, resume=resume,
            match_score=score, matched_skills=', '.join(matched),
            status='pending',
        )

        self.stdout.write(self.style.SUCCESS('✓ Demo data created.'))
        self.stdout.write(self.style.SUCCESS('  Recruiter login : recruiter1 / demo1234'))
        self.stdout.write(self.style.SUCCESS('  Candidate login : candidate1 / demo1234'))
        self.stdout.write(self.style.SUCCESS(f'  Sample application match score: {score}%'))
