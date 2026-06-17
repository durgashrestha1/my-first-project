
from .models import CustomerProfile
from jobs.models import TechnicianProfile
from payment.models import TechnicianSubscription


def technician_name_context(request):
    """
    Provides the latest technician profile and subscription info
    to all templates automatically.
    """
    context = {
        'global_technician_profile': None,
        'is_subscribed': False,
        'subscription_plan': "Free Plan (No Profile)"
    }

    if request.user.is_authenticated:
        # Fetch latest profile
        profile = TechnicianProfile.objects.filter(user=request.user).first()
        context['global_technician_profile'] = profile

        # Fetch subscription info
        subscription = TechnicianSubscription.objects.filter(
            technician=request.user, is_verified=True
        ).first()

        if subscription:
            context['is_subscribed'] = True
            context['subscription_plan'] = "Registered"
        elif profile:
            context['subscription_plan'] = "Free Plan (Profile Created)"

    return context


def customer_profile_picture(request):
    if request.user.is_authenticated:
        try:
            profile = CustomerProfile.objects.get(user=request.user)
            return {"customer_profile_picture": profile.profile_photo}
        except CustomerProfile.DoesNotExist:
            return {"customer_profile_picture": None}
    return {"customer_profile_picture": None}
