

# Import your new models
from .models import Payment, JobInterest, Feedback
from django.shortcuts import redirect
from django.contrib.auth import logout
from .models import JobInterest, Feedback, JobApplication, TechnicianProfile
from .models import JobApplication
from jobs.models import JobPost, JobInterest, JobApplication, Feedback, TechnicianProfile
from .models import JobPost, JobInterest, Payment
from .models import JobPost, JobInterest, JobApplication, Payment
from .models import CustomerProfile
from jobs.models import TechnicianProfile, JobApplication, JobInterest, Feedback
from django.shortcuts import render, redirect, get_object_or_404
from .models import TechnicianProfile, JobApplication, JobInterest, Feedback
from .forms import TechnicianProfileEditForm
from .models import TechnicianProfile, JobApplication, JobInterest, Feedback, JobPost
from payment.models import TechnicianSubscription
from django.shortcuts import render, get_object_or_404
from .forms import TechnicianProfileEditForm  # The editable form we discussed
from .models import TechnicianProfile
from .forms import TechnicianProfileForm
from django.shortcuts import render, redirect
from .models import Feedback
from django.db.models import Avg
from .models import JobApplication, JobInterest, Payment, Feedback
from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q
from .models import JobPost, JobInterest
from django.shortcuts import get_object_or_404, redirect
from django.shortcuts import get_object_or_404
import difflib
from .models import Payment

from django.urls import reverse
from chat.models import ChatRoom, Message
from .models import JobPost
from django.shortcuts import render
from jobs.models import JobPost  # Import JobPost here
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render, redirect

from auth_app.models import UserProfile, Technician
from .models import JobPost, TechnicianProfile, Skill


User = get_user_model()


@login_required
def Customer_Dashboard(request):
    # Existing chatroom and notification code ...
    chatrooms = ChatRoom.objects.filter(customer=request.user)
    unread_count = Message.objects.filter(
        chatroom__in=chatrooms, is_read=False).exclude(sender=request.user).count()
    notifications = []
    for room in chatrooms:
        room_unread_count = Message.objects.filter(
            chatroom=room, is_read=False).exclude(sender=request.user).count()
        if room_unread_count > 0:
            technician = room.technician
            try:
                profile = technician.technician_profile
                profile_photo_url = profile.profile_photo.url if profile.profile_photo else None
            except TechnicianProfile.DoesNotExist:
                profile_photo_url = None

            notifications.append({
                'chatroom_id': room.id,
                'technician_id': technician.id,
                'technician_name': technician.first_name or technician.username,
                'profile_photo_url': profile_photo_url,
                'view_profile_url': reverse('view_technician_profile', kwargs={'technician_id': technician.id}),
                'unread_count': room_unread_count,
            })

    chatroom_data = []
    for room in chatrooms:
        last_message = Message.objects.filter(
            chatroom=room).order_by('-timestamp').first()
        unread = Message.objects.filter(
            chatroom=room, is_read=False).exclude(sender=request.user).count()
        chatroom_data.append({
            'room': room,
            'last_message': last_message,
            'unread_count': unread,
        })

    # Existing job data
    jobs = JobPost.objects.filter(
        customer=request.user).order_by('-created_at')
    total_jobs_count = jobs.count()
    customer_name = request.user.first_name or request.user.username
    available_skills = Skill.objects.all()

    # NEW: Fetch ongoing jobs - jobs with assigned technicians
    from .models import JobInterest

    ongoing_interests = JobInterest.objects.filter(
        job__customer=request.user,
        status__in=['assigned', 'payment_pending']   # include both statuses
    ).select_related('job', 'technician').order_by('-timestamp')

    # Convert queryset to list of dicts for easier template usage
   # Convert queryset to list of dicts for easier template usage
    ongoing_jobs = [{
        'job': interest.job,
        'technician': interest.technician,
        'status': interest.status   # add this
    } for interest in ongoing_interests]

    active_jobs_count = ongoing_interests.count()

    # Completed jobs count (we can do this after active jobs)
    completed_interests = JobInterest.objects.filter(
        job__customer=request.user,
        status='completed'
    )
    completed_jobs_count = completed_interests.count()
    return render(request, 'jobs/Customer_Dashboard.html', {
        'jobs': jobs,
        'total_jobs_count': total_jobs_count,
        'customer_name': customer_name,
        'available_skills': available_skills,
        'chatrooms': chatrooms,
        'unread_count': unread_count,
        'chat_notifications': notifications,
        'ongoing_jobs': ongoing_jobs,  # Pass processed list
        'active_jobs_count': active_jobs_count,
        'completed_jobs_count': completed_jobs_count,
        'chatroom_data': chatroom_data,
    })

# View the profile of the technician who have applied to a particular job from the notification in the customer dashboard


@login_required
def view_technician_profile_from_notification(request, technician_id):
    # Get the User object of the technician
    technician_user = get_object_or_404(User, id=technician_id)

    # Get the technician's profile
    profile = get_object_or_404(TechnicianProfile, user=technician_user)

    # ✅ Fetch all feedbacks for this technician
    feedbacks = Feedback.objects.filter(
        job_interest__technician=technician_user)

    # Render the template
    return render(request, 'jobs/Technician_Notification_Profile.html', {
        'technician': profile,
        'feedbacks': feedbacks,  # Pass the feedbacks to the template
    })


@login_required
def search_technicians_by_skill(request):
    selected_skill = request.GET.get('skill')
    location_query = request.GET.get('location', '').strip()

    if selected_skill:
        technicians = TechnicianProfile.objects.filter(
            skills__name=selected_skill
        ).distinct()

        if location_query:
            # Convert all to lowercase for case-insensitive matching
            location_query_lower = location_query.lower()
            all_locations = TechnicianProfile.objects.values_list(
                'preferred_location', flat=True).distinct()
            all_locations_list = [loc.lower() for loc in all_locations]

            # Get close matches with lower cutoff for fuzziness
            close_matches = difflib.get_close_matches(
                location_query_lower, all_locations_list, n=5, cutoff=0.3)

            if close_matches:
                # Convert matched locations back to original form (preserve case)
                matched_technicians = technicians.filter(
                    preferred_location__iexact=close_matches[0])
                for match in close_matches[1:]:
                    matched_technicians |= technicians.filter(
                        preferred_location__iexact=match)
                technicians = matched_technicians
            else:
                technicians = TechnicianProfile.objects.none()

    else:
        technicians = TechnicianProfile.objects.none()

    customer_name = request.user.first_name or request.user.username

    return render(request, 'jobs/Customer_Selected_Technician.html', {
        'technicians': technicians,
        'selected_skill': selected_skill,
        'location_query': location_query,
        'customer_name': customer_name,
    })


@login_required
def customer_post_job(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        date = request.POST.get('preferred_date')
        time = request.POST.get('preferred_time')
        budget = request.POST.get('budget')
        location = request.POST.get('location')
        image = request.FILES.get('photo')

        # Get logged in customer
        user_profile = UserProfile.objects.get(user=request.user)
        if user_profile.user_type != 'customer':
            return HttpResponse("Unauthorized", status=403)

        JobPost.objects.create(
            customer=request.user,
            title=title,
            description=description,
            preferred_date=date,
            preferred_time=time,
            budget=budget,
            location=location,
            image=image
        )

        messages.success(request, "Job posted successfully!")

    # -------------------------------
    # Sidebar-required data (ONLY)
    # -------------------------------

    customer_name = request.user.first_name or request.user.username

    total_jobs_count = JobPost.objects.filter(
        customer=request.user
    ).count()

    active_jobs_count = JobInterest.objects.filter(
        job__customer=request.user,
        status__in=['assigned', 'payment_pending']
    ).values('job').distinct().count()

    completed_jobs_count = JobInterest.objects.filter(
        job__customer=request.user,
        status='completed'
    ).values('job').distinct().count()

    return render(request, 'jobs/Customer_Post_Job.html', {
        'customer_name': customer_name,
        'total_jobs_count': total_jobs_count,
        'active_jobs_count': active_jobs_count,
        'completed_jobs_count': completed_jobs_count,
    })

# @login_required
# def customer_post_job(request):
#     if request.method == 'POST':
#         title = request.POST.get('title')
#         description = request.POST.get('description')
#         date = request.POST.get('preferred_date')
#         time = request.POST.get('preferred_time')
#         budget = request.POST.get('budget')
#         location = request.POST.get('location')
#         image = request.FILES.get('photo')

#         # Get logged in customer
#         user_profile = UserProfile.objects.get(user=request.user)
#         if user_profile.user_type != 'customer':
#             return HttpResponse("Unauthorized", status=403)

#         JobPost.objects.create(
#             customer=request.user,
#             title=title,
#             description=description,
#             preferred_date=date,
#             preferred_time=time,
#             budget=budget,
#             location=location,
#             image=image
#         )

#         # Add success message here:
#         messages.success(request, "Job posted successfully!")


#     return render(request, 'jobs/Customer_Post_Job.html')


@login_required
def technician_dashboard(request):
    user = request.user

    # Get technician profile
    try:
        profile = TechnicianProfile.objects.get(user=user)
        has_profile = True
    except TechnicianProfile.DoesNotExist:
        profile = None
        has_profile = False

    # Check subscription
    try:
        subscription = TechnicianSubscription.objects.get(
            technician=user, is_verified=True)
        is_subscribed = True
    except TechnicianSubscription.DoesNotExist:
        subscription = None
        is_subscribed = False

    # Initialize metrics
    jobs_applied_count = jobs_accepted_count = jobs_completed_count = average_rating = 0

    if has_profile:  # Only track metrics if technician has a profile
        # Jobs applied (exclude rejected)
        jobs_applied_count = JobInterest.objects.filter(
            technician=user
        ).exclude(status='rejected').count()

        # Jobs assigned or completed
        jobs_accepted_count = JobInterest.objects.filter(
            technician=user,
            status__in=['assigned', 'completed']
        ).count()

        # Jobs completed
        jobs_completed_count = JobInterest.objects.filter(
            technician=user, status='completed').count()

        # Average rating
        avg = Feedback.objects.filter(
            job_interest__technician=user
        ).aggregate(Avg('rating'))['rating__avg']
        average_rating = round(avg, 1) if avg else 0

    # Job IDs for highlighting
    assigned_to_me_job_ids = set(
        JobInterest.objects.filter(
            technician=user, status__in=['assigned', 'completed']
        ).values_list('job_id', flat=True)
    )

    applied_job_ids = set(
        JobInterest.objects.filter(
            technician=user).values_list('job_id', flat=True)
    )

    assigned_job_ids = set(
        JobInterest.objects.filter(
            status='assigned').values_list('job_id', flat=True)
    )

    rejected_job_ids = set(
        JobInterest.objects.filter(
            technician=user, status='rejected'
        ).values_list('job_id', flat=True)
    )

    # Fetch jobs based on skills
    if profile:
        technician_skills = profile.skills.values_list('name', flat=True)
        jobs = JobPost.objects.filter(
            title__in=technician_skills).order_by('-created_at')
        # Include jobs assigned to this technician
        assigned_to_me_jobs = JobPost.objects.filter(
            id__in=assigned_to_me_job_ids)
        jobs = (jobs | assigned_to_me_jobs).distinct().order_by('-created_at')
    else:
        jobs = JobPost.objects.all().order_by('-created_at')

    # Free plan logic: limit to 5 jobs and show alert
    MAX_FREE_JOBS = 5
    if not is_subscribed:
        free_plan_limit_reached = True  # always show alert for free plan
        jobs = jobs[:MAX_FREE_JOBS]  # limit jobs displayed
    else:
        free_plan_limit_reached = False

    # Determine plan label
    if is_subscribed:
        plan_label = "Registered"
    elif has_profile:
        plan_label = "Free Plan (Profile Created)"
    else:
        plan_label = "Free Plan (No Profile)"

    context = {
        'technician_name': user.first_name or user.username,
        'jobs': jobs,
        'has_profile': has_profile,
        'is_subscribed': is_subscribed,
        'subscription_plan': plan_label,
        'technician_profile': profile,
        'assigned_to_me_job_ids': assigned_to_me_job_ids,
        'applied_job_ids': applied_job_ids,
        'assigned_job_ids': assigned_job_ids,
        'rejected_job_ids': rejected_job_ids,
        'jobs_applied_count': jobs_applied_count,
        'jobs_accepted_count': jobs_accepted_count,
        'jobs_completed_count': jobs_completed_count,
        'average_rating': average_rating,
        'free_plan_limit_reached': free_plan_limit_reached,  # Flag for template alert
    }

    return render(request, 'jobs/Technician_Dashboard.html', context)


@login_required
def verify_payment(request, payment_id):
    payment = get_object_or_404(
        Payment, id=payment_id, job_interest__technician=request.user
    )

    if not payment.is_verified:
        payment.is_verified = True
        payment.save()

        # Mark JobInterest as completed
        interest = payment.job_interest
        interest.status = 'completed'
        interest.save()

        # ✅ Mark JobPost as completed
        job = interest.job
        job.status = 'completed'
        job.save()

        messages.success(request, "Payment verified successfully!")

    return redirect('technician_view_payment')


@login_required
def apply_for_job(request, job_id):
    # Ensure only technicians can apply
    if not hasattr(request.user, 'technician_profile'):
        messages.error(request, "Only technicians can apply for jobs.")
        return redirect('Technician_Dashboard')

    # Get the job
    job = get_object_or_404(JobPost, id=job_id)

    # Create JobApplication if not already applied
    interest, created = JobInterest.objects.get_or_create(
        job=job,
        technician=request.user,
        defaults={'status': 'pending'}
    )

    # Flash messages
    if created:
        messages.success(
            request, "You have successfully applied for this job.")
    else:
        messages.info(request, "You have already applied for this job.")

    # Redirect back to technician dashboard
    return redirect('technician_dashboard')


@login_required
def Technician_Create_Profile(request):
    user = request.user

    # Prevent duplicate profile creation
    if TechnicianProfile.objects.filter(user=user).exists():
        messages.info(request, "You have already created your profile.")
        # Change to your actual URL name
        return redirect('technician_dashboard')

    if request.method == "POST":
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        skills = request.POST.getlist('skills')
        experience = request.POST.get('experience')
        current_location = request.POST.get('current_location')
        preferred_location = request.POST.get('preferred_location')
        profile_photo = request.FILES.get('profile_photo')

        # Create profile (only if it does not already exist)
        profile = TechnicianProfile.objects.create(
            user=user,
            full_name=full_name,
            email=email,
            phone=phone,
            address=address,
            experience=experience,
            current_location=current_location,
            preferred_location=preferred_location,
            profile_photo=profile_photo if profile_photo else None
        )
        for skill_name in skills:
            skill_obj = Skill.objects.get(name=skill_name)
            profile.skills.add(skill_obj)

        messages.success(
            request, f"Welcome {full_name}! Your profile has been created successfully.")
        return redirect('technician_dashboard')

    else:
        # For GET request – Pre-fill data from Technician model
        try:
            technician = Technician.objects.get(email=user.email)
            context = {
                'full_name': technician.full_name,
                'email': technician.email,
                'phone': technician.phone,
                'address': technician.address,
            }
        except Technician.DoesNotExist:
            context = {
                'full_name': '',
                'email': user.email,
                'phone': '',
                'address': '',
            }

        context['available_skills'] = Skill.objects.all()

        return render(request, 'jobs/Technician_Create_Profile.html', context)

# for the activities.html   (posted job)


@login_required
def Customer_Activities(request):
    from chat.models import Message
    from django.contrib.auth import get_user_model

    User = get_user_model()
    customer_name = request.user.first_name or request.user.username

    # Fetch all jobs posted by the customer
    jobs = JobPost.objects.filter(
        customer=request.user
    ).order_by('-created_at')

    job_with_interests = []

    for job in jobs:
        # All JobInterests for this job
        interests = list(
            job.interested_technicians.select_related(
                'technician__technician_profile'
            )
        )

        # Include technicians who messaged but have no JobInterest
        messaged_technicians = Message.objects.filter(
            related_job=job,
            sender__technician_profile__isnull=False
        ).exclude(
            sender__in=[i.technician for i in interests]
        ).values_list('sender', flat=True)

        for tech_id in messaged_technicians:
            tech_user = User.objects.get(id=tech_id)
            interest, created = JobInterest.objects.get_or_create(
                job=job,
                technician=tech_user,
                defaults={'status': 'pending'}
            )
            interests.append(interest)

        job_with_interests.append({
            'job': job,
            'interests': interests,
        })

    # -------------------------------
    # Sidebar-required data (ONLY)
    # -------------------------------

    total_jobs_count = JobPost.objects.filter(
        customer=request.user
    ).count()

    active_jobs_count = JobInterest.objects.filter(
        job__customer=request.user,
        status__in=['assigned', 'payment_pending']
    ).values('job').distinct().count()

    completed_jobs_count = JobInterest.objects.filter(
        job__customer=request.user,
        status='completed'
    ).values('job').distinct().count()

    context = {
        'job_with_interests': job_with_interests,
        'customer_name': customer_name,
        'total_jobs_count': total_jobs_count,
        'active_jobs_count': active_jobs_count,
        'completed_jobs_count': completed_jobs_count,
    }

    return render(request, 'jobs/Customer_Activities.html', context)


@login_required
def assign_technician(request, job_id, technician_id):
    if request.method != 'POST':
        return HttpResponse(status=405)  # Method Not Allowed

    # Ensure this job belongs to the logged-in customer
    job = get_object_or_404(JobPost, id=job_id, customer=request.user)

    # Ensure the technician exists
    technician = get_object_or_404(User, id=technician_id)

    # Ensure the JobInterest exists
    interest = get_object_or_404(JobInterest, job=job, technician=technician)

    # ✅ Assign this technician
    interest.status = 'assigned'
    interest.save()

    # ✅ Update the JobPost
    job.assigned_technician = technician
    job.status = 'ongoing'
    job.save()

    # ✅ Reject all other applications
    JobInterest.objects.filter(job=job).exclude(
        id=interest.id).update(status='rejected')

    messages.success(
        request,
        f'Technician {technician.technician_profile.full_name} assigned successfully.'
    )

    return redirect('Customer_Activities')


@login_required
def reject_technician(request, job_id, technician_id):
    job = get_object_or_404(JobPost, id=job_id, customer=request.user)
    interest = get_object_or_404(
        JobInterest, job=job, technician_id=technician_id)

    interest.status = 'rejected'
    interest.save()

    messages.success(
        request, f'Technician {interest.technician.technician_profile.full_name} rejected successfully.'
    )
    return redirect('Customer_Activities')

# mark as completed


@login_required
def customer_mark_completed_job(request, job_id, technician_id):
    interest = get_object_or_404(
        JobInterest,
        job_id=job_id,
        technician_id=technician_id,
        status__in=['assigned', 'payment_pending']
    )

    if request.method == 'POST':
        account_number = request.POST.get('account_number')
        amount = request.POST.get('amount')
        voucher = request.FILES.get('voucher')
        rating = request.POST.get('rating')
        feedback_text = request.POST.get('feedback')

        Payment.objects.update_or_create(
            job_interest=interest,
            defaults={
                'account_number': account_number,
                'amount': amount,
                'voucher': voucher,
            }
        )

        if rating or feedback_text:
            Feedback.objects.update_or_create(
                job_interest=interest,
                defaults={
                    'rating': int(rating) if rating else 0,
                    'feedback_text': feedback_text,
                }
            )

        interest.status = 'payment_pending'
        interest.save()

        # Show success message on the same page
        messages.success(
            request, "Job marked as completed and payment/feedback saved successfully!")

    # Render the same template for both GET and POST
    return render(request, 'jobs/Customer_Mark_Completed_Job.html', {
        'job': interest.job,
        'technician': interest.technician,
    })


# technician view payment to verify customer voucher
@login_required
def technician_view_payment(request):
    from payment.models import TechnicianSubscription
    from django.db.models import Avg

    user = request.user

    # Profile
    try:
        profile = TechnicianProfile.objects.get(user=user)
        has_profile = True
    except TechnicianProfile.DoesNotExist:
        profile = None
        has_profile = False

    # Subscription
    try:
        TechnicianSubscription.objects.get(
            technician=user, is_verified=True
        )
        is_subscribed = True
    except TechnicianSubscription.DoesNotExist:
        is_subscribed = False

    # Payments and feedbacks
    payments = Payment.objects.filter(
        job_interest__technician=user
    ).select_related('job_interest__job')

    feedbacks = Feedback.objects.filter(
        job_interest__technician=user
    ).select_related('job_interest__job')

    # Plan label
    if is_subscribed:
        plan_label = "Registered"
    elif has_profile:
        plan_label = "Free Plan (Profile Created)"
    else:
        plan_label = "Free Plan (No Profile)"

    # Metrics (same as feedback view)
    jobs_applied_count = jobs_accepted_count = jobs_completed_count = average_rating = 0

    if is_subscribed:
        # Jobs applied
        jobs_applied_count = JobInterest.objects.filter(
            technician=user
        ).exclude(status='rejected').count()

        # Jobs accepted (assigned + completed)
        jobs_accepted_count = JobInterest.objects.filter(
            technician=user,
            status__in=['assigned', 'completed']
        ).count()

        # Jobs completed
        jobs_completed_count = JobInterest.objects.filter(
            technician=user,
            status='completed'
        ).count()

        # Average rating
        avg = Feedback.objects.filter(
            job_interest__technician=user
        ).aggregate(Avg('rating'))['rating__avg']
        average_rating = round(avg, 1) if avg else 0

    context = {
        'technician_name': user.first_name or user.username,
        'technician_profile': profile,
        'has_profile': has_profile,
        'is_subscribed': is_subscribed,
        'subscription_plan': plan_label,
        'payments': payments,
        'feedbacks': feedbacks,
        # ✅ Metrics
        'jobs_applied_count': jobs_applied_count,
        'jobs_accepted_count': jobs_accepted_count,
        'jobs_completed_count': jobs_completed_count,
        'average_rating': average_rating,
    }

    return render(request, 'jobs/Technician_View_Payment.html', context)


@login_required
def view_technician_feedback(request):
    from payment.models import TechnicianSubscription
    from jobs.models import JobApplication, JobInterest, Feedback
    from django.db.models import Avg

    technician = request.user

    # Profile
    try:
        profile = TechnicianProfile.objects.get(user=technician)
        has_profile = True
    except TechnicianProfile.DoesNotExist:
        profile = None
        has_profile = False

    # Subscription
    try:
        TechnicianSubscription.objects.get(
            technician=technician, is_verified=True
        )
        is_subscribed = True
    except TechnicianSubscription.DoesNotExist:
        is_subscribed = False

    if is_subscribed:
        plan_label = "Registered"
    elif has_profile:
        plan_label = "Free Plan (Profile Created)"
    else:
        plan_label = "Free Plan (No Profile)"

    # Feedbacks
    feedback_list = Feedback.objects.filter(
        job_interest__technician=technician
    ).select_related('job_interest__job').order_by('-feedback_date')

    # Metrics (same as dashboard)
    jobs_applied_count = jobs_accepted_count = jobs_completed_count = average_rating = 0

    if is_subscribed:
        # Jobs applied
        jobs_applied_count = JobInterest.objects.filter(
            technician=technician
        ).exclude(status='rejected').count()

        # Jobs assigned (both assigned + completed)
        jobs_accepted_count = JobInterest.objects.filter(
            technician=technician, status__in=['assigned', 'completed']
        ).count()

        # Jobs completed
        jobs_completed_count = JobInterest.objects.filter(
            technician=technician, status='completed'
        ).count()

        # Average rating
        avg = Feedback.objects.filter(
            job_interest__technician=technician
        ).aggregate(Avg('rating'))['rating__avg']
        average_rating = round(avg, 1) if avg else 0

    context = {
        'technician_name': technician.first_name or technician.username,
        'feedback_list': feedback_list,
        'average_rating': average_rating,
        'technician_profile': profile,
        'has_profile': has_profile,
        'is_subscribed': is_subscribed,
        'subscription_plan': plan_label,
        'jobs_applied_count': jobs_applied_count,
        'jobs_accepted_count': jobs_accepted_count,
        'jobs_completed_count': jobs_completed_count,
    }

    return render(request, 'jobs/View_Technician_Feedback.html', context)


# technician settings ko
# auth_app/views.py


@login_required
def technician_settings(request):
    technician_profile = getattr(request.user, 'technician_profile', None)
    if not technician_profile:
        # Optionally, create a profile if it doesn't exist
        from .models import TechnicianProfile
        technician_profile = TechnicianProfile.objects.create(
            user=request.user)

    if request.method == 'POST':
        form = TechnicianProfileForm(
            request.POST, request.FILES, instance=technician_profile)
        if form.is_valid():
            form.save()
            return redirect('technician_settings')
    else:
        form = TechnicianProfileForm(instance=technician_profile)

    context = {
        'form': form,
        'technician_name': request.user.full_name,
    }
    return render(request, 'jobs/Technician_Settings.html', context)


@login_required
def technician_settings(request):
    user = request.user

    # Get technician profile or create if not exists
    profile, created = TechnicianProfile.objects.get_or_create(user=user)
    has_profile = profile is not None

    # Check subscription
    try:
        subscription = TechnicianSubscription.objects.get(
            technician=user, is_verified=True
        )
        is_subscribed = True
    except TechnicianSubscription.DoesNotExist:
        subscription = None
        is_subscribed = False

    # Initialize metrics
    jobs_applied_count = JobInterest.objects.filter(
        technician=user
    ).exclude(status='reject').count()
    jobs_accepted_count = JobInterest.objects.filter(
        technician=user, status__in=['assigned', 'completed']
    ).count()
    jobs_completed_count = JobInterest.objects.filter(
        technician=user, status='completed'
    ).count()
    avg_rating = Feedback.objects.filter(
        job_interest__technician=user
    ).aggregate(Avg('rating'))['rating__avg']
    average_rating = round(avg_rating, 1) if avg_rating else 0

    # Plan label
    if is_subscribed:
        plan_label = "Registered"
    elif has_profile:
        plan_label = "Free Plan (Profile Created)"
    else:
        plan_label = "Free Plan (No Profile)"

    # Handle profile edit form (ManyToMany skills handled properly)
    if request.method == "POST":
        form = TechnicianProfileEditForm(
            request.POST, request.FILES, instance=profile
        )
        if form.is_valid():
            profile = form.save(commit=False)  # Save profile fields first
            profile.save()
            form.save_m2m()  # Save ManyToManyField (skills)
            messages.success(request, "Profile updated successfully!")
            profile.refresh_from_db()  # Refresh profile for context processor
            return redirect('technician_settings')  # Prevent form resubmission
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = TechnicianProfileEditForm(instance=profile)

    context = {
        'form': form,
        'technician_profile': profile,
        'has_profile': has_profile,
        'is_subscribed': is_subscribed,
        'subscription_plan': plan_label,
        'jobs_applied_count': jobs_applied_count,
        'jobs_accepted_count': jobs_accepted_count,
        'jobs_completed_count': jobs_completed_count,
        'average_rating': average_rating,
    }

    return render(request, 'jobs/Technician_Settings.html', context)


# customer profile picture


@login_required
def customer_create_profile(request):
    # Get or create a profile for the logged-in user
    profile, created = CustomerProfile.objects.get_or_create(
        user=request.user,
        defaults={
            "full_name": request.user.get_full_name() or request.user.username,
            "email": request.user.email or "",
        },
    )

    if request.method == "POST":
        # Only update profile photo (and create if needed)
        photo = request.FILES.get("profile_photo")
        if photo:
            profile.profile_photo = photo
            profile.save()
            messages.success(request, "Profile picture updated successfully.")
        else:
            messages.error(request, "Please select a valid image to upload.")

        # Redirect back to dashboard after update
        return redirect("Customer_Dashboard")

    # If GET → show normal profile creation/edit page (in case you use it elsewhere)
    return render(request, "Customer_Create_Profile.html", {"profile": profile})

# customer payment history


@login_required
def customer_payment_history(request):
    # Get all payments related to the logged-in customer
    payments = Payment.objects.filter(
        job_interest__job__customer=request.user
    ).order_by('-created_at')

    # Attach technician full name to each payment
    for payment in payments:
        technician_user = payment.job_interest.technician
        try:
            profile = TechnicianProfile.objects.get(user=technician_user)
            payment.technician_full_name = profile.full_name
        except TechnicianProfile.DoesNotExist:
            payment.technician_full_name = (
                technician_user.get_full_name() or technician_user.username
            )

    customer_name = request.user.first_name or request.user.username

    total_jobs_count = JobPost.objects.filter(
        customer=request.user
    ).count()

    active_jobs_count = JobInterest.objects.filter(
        job__customer=request.user,
        status__in=['assigned', 'payment_pending']
    ).values('job').distinct().count()

    completed_jobs_count = JobInterest.objects.filter(
        job__customer=request.user,
        status='completed'
    ).values('job').distinct().count()

    context = {
        "payments": payments,
        "customer_name": customer_name,
        "total_jobs_count": total_jobs_count,
        "active_jobs_count": active_jobs_count,
        "completed_jobs_count": completed_jobs_count,
    }

    return render(request, "jobs/Customer_Payment_History.html", context)


@login_required
def technician_completed_jobs(request):
    user = request.user

    # Get technician profile
    try:
        profile = TechnicianProfile.objects.get(user=user)
        has_profile = True
    except TechnicianProfile.DoesNotExist:
        profile = None
        has_profile = False

    # Determine plan label
    try:
        TechnicianSubscription.objects.get(technician=user, is_verified=True)
        is_subscribed = True
    except TechnicianSubscription.DoesNotExist:
        is_subscribed = False

    if is_subscribed:
        plan_label = "Registered"
    elif has_profile:
        plan_label = "Free Plan (Profile Created)"
    else:
        plan_label = "Free Plan (No Profile)"

    # Metrics
    jobs_applied_count = JobInterest.objects.filter(
        technician=user
    ).exclude(status='rejected').count()

    jobs_accepted_count = JobInterest.objects.filter(
        technician=user,
        status__in=['assigned', 'completed']
    ).count()

    jobs_completed_count = JobInterest.objects.filter(
        technician=user,
        status='completed'
    ).count()

    avg = Feedback.objects.filter(
        job_interest__technician=user
    ).aggregate(Avg('rating'))['rating__avg']
    average_rating = round(avg, 1) if avg else 0

    # Fetch completed jobs
    completed_interests = JobInterest.objects.filter(
        technician=user,
        status='completed'
    ).select_related('job', 'job__customer', 'technician')
    completed_jobs = [interest.job for interest in completed_interests]

    context = {
        'completed_jobs': completed_jobs,
        'technician_profile': profile,
        'technician_name': getattr(profile, 'full_name', user.username),
        'is_subscribed': is_subscribed,         # Added subscription status
        'subscription_plan': plan_label,        # Added plan label
        'jobs_applied_count': jobs_applied_count,
        'jobs_accepted_count': jobs_accepted_count,
        'jobs_completed_count': jobs_completed_count,
        'average_rating': average_rating,
    }

    return render(request, 'jobs/Technician_Completed_Jobs.html', context)


# FOR LOGOUT


def user_logout(request):
    logout(request)
    return redirect('home')  # Redirect to your index/home page
