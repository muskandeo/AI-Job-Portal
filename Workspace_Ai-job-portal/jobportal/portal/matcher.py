"""
AI skill matching engine.
Compares candidate resume skills with job required skills
and returns a match percentage + list of matched skills.
"""

import re

# Common skill synonyms / aliases so that "js" matches "javascript", etc.
SYNONYMS = {
    'js': 'javascript',
    'ts': 'typescript',
    'py': 'python',
    'reactjs': 'react',
    'vuejs': 'vue',
    'nodejs': 'node',
    'postgres': 'postgresql',
    'gcp': 'google cloud',
    'aws': 'amazon web services',
    'ml': 'machine learning',
    'dl': 'deep learning',
    'ai': 'artificial intelligence',
    'nlp': 'natural language processing',
    'css3': 'css',
    'html5': 'html',
    'c++': 'cpp',
    'c#': 'csharp',
    'rest api': 'rest',
    'restful': 'rest',
}


def normalize(skill):
    skill = skill.strip().lower()
    skill = re.sub(r'[^a-z0-9+#. ]', '', skill)
    skill = skill.strip()
    return SYNONYMS.get(skill, skill)


def compute_match(job_skills_text, resume_skills_text):
    """
    Returns (match_percentage, matched_skills_list, missing_skills_list)
    match_percentage is based on how many of the REQUIRED job skills
    are present in the candidate's resume skills.
    """
    job_skills = set(normalize(s) for s in job_skills_text.split(',') if s.strip())
    resume_skills = set(normalize(s) for s in resume_skills_text.split(',') if s.strip())

    if not job_skills:
        return 0.0, [], []

    matched = job_skills & resume_skills
    missing = job_skills - resume_skills

    # Weight: matched / total required
    score = (len(matched) / len(job_skills)) * 100.0

    # Preserve original-cased skill names for display
    matched_display = [s.strip() for s in job_skills_text.split(',') if s.strip()
                       and normalize(s) in matched]
    missing_display = [s.strip() for s in job_skills_text.split(',') if s.strip()
                       and normalize(s) in missing]

    return round(score, 1), matched_display, missing_display
