from .models import AdminProfile
from .models import SiteSettings


def site_settings(request):
    settings = SiteSettings.objects.first()
    return {
        'site_logo_url': settings.logo.url if settings and settings.logo else ''
    }


def admin_profile(request):
    profile = None
    if request.user.is_authenticated and request.user.is_staff:
        profile = AdminProfile.objects.filter(user=request.user).first()
    return {
        'admin_profile_picture': profile.picture.url if profile and profile.picture else ''
    }
