from jobs.models import JobPost, Skill


def customer_name_context(request):
    if request.user.is_authenticated:
        total_jobs_count = JobPost.objects.filter(
            customer=request.user).count()
        available_skills = Skill.objects.all()
        return {
            'customer_name': request.user.first_name,
            'total_jobs_count': total_jobs_count,
            'available_skills': available_skills,
        }
    return {}


def site_logo(request):
    # For now, return a static logo URL
    logo_url = '/static/Logo.png'  # adjust this path to your actual static logo file

    return {'site_logo_url': logo_url}

# from jobs.models import JobPost

# def customer_name_context(request):
#     if request.user.is_authenticated:
#         total_jobs_count = JobPost.objects.filter(
#             customer=request.user).count()
#         return {
#             'customer_name': request.user.first_name,
#             'total_jobs_count': total_jobs_count
#         }
#     return {}
