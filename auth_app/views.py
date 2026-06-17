

import difflib
import difflib  # <-- Make sure this is imported
from jobs.models import TechnicianProfile, Skill
import difflib  # ✅ Add this import at the top
from django.db.models import Q
from jobs.models import TechnicianProfile
from jobs.models import Skill  # ADD this import at the top
from jobs.models import JobPost  # Make sure this import is at the top of the file
from .form import ProfileImageForm  # assuming your file is form.py
from django.shortcuts import redirect
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import make_password
from django.core.mail import send_mail
from .models import Customer, Technician, UserProfile
import random
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from .form import ProfileImageForm
from django.views.decorators.csrf import csrf_exempt
from jobs.models import JobPost

from django.shortcuts import render
from .models import Customer, Technician

from django.shortcuts import render
from .models import UserProfile


from django.db.models import Sum

# or Subscription if that's the model

from auth_app.models import Customer, Technician
# make sure this import is correct
from payment.models import TechnicianSubscription


def home(request):
   return render(request, "auth_app/index.html")




def Customer_Login(request):
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')

        users = User.objects.filter(email=email)

        if not users.exists():
            return render(request, 'auth_app/Customer_Login.html', {
                'error': 'No user with this email.'
            })

        for user_obj in users:
            profile = UserProfile.objects.get(user=user_obj)
            if profile.user_type != 'customer':
                return render(request, 'auth_app/Customer_Login.html', {'error': 'This login is only for customers.'})

            user = authenticate(
                request, username=user_obj.username, password=password)
            if user is not None:
                login(request, user)
                return redirect('Customer_Dashboard')

        return render(request, 'auth_app/Customer_Login.html', {
            'error': 'Incorrect password.'
        })

    return render(request, 'auth_app/Customer_Login.html')


def Technician_Login(request):
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')

        users = User.objects.filter(email=email)

        if not users.exists():
            return render(request, 'auth_app/Technician_Login.html', {
                'error': 'No user with this email.'
            })

        for user_obj in users:
            profile = UserProfile.objects.get(user=user_obj)
            if profile.user_type != 'technician':
                return render(request, 'auth_app/Technician_Login.html', {'error': 'This login is only for technicians.'})

            user = authenticate(
                request, username=user_obj.username, password=password)
            if user is not None:
                login(request, user)
                return redirect('technician_dashboard')

        return render(request, 'auth_app/Technician_Login.html', {
            'error': 'Incorrect password.'
        })

    return render(request, 'auth_app/Technician_Login.html')


def Customer_registration(request):
    return render(request, "auth_app/Customer_registration.html")


def Customer_register(request):
    if request.method == 'POST':
        name = request.POST.get('fullName')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirmPassword')

        if password != confirm_password:
            return render(request, 'auth_app/Customer_registration.html', {
                'error': 'Passwords do not match'
            })

        if User.objects.filter(email=email).exists():
            return render(request, 'auth_app/Customer_registration.html', {
                'error': 'Email is already registered'
            })

        otp = str(random.randint(100000, 999999))
        request.session['otp'] = otp
        request.session['registration_data'] = {
            'name': name,
            'email': email,
            'phone': phone,
            'address': address,
            'password': password
        }

        send_mail(
            subject='SewaMitra OTP Verification',
            message=f'Hello {name},\n\nYour OTP code for SewaMitra registration is: {otp}\n\nDo not share it with anyone.',
            from_email='noreply@sewamitra.com',
            recipient_list=[email],
            fail_silently=False,
        )

        return redirect('OTP_Verification')

    return redirect('Customer_registration')


def OTP_Verification(request):
    return render(request, 'auth_app/OTP_Verification.html')


def verify_customer_otp(request):
    if request.method == "POST":
        otp = ''.join([
            request.POST.get("digit1", ""),
            request.POST.get("digit2", ""),
            request.POST.get("digit3", ""),
            request.POST.get("digit4", ""),
            request.POST.get("digit5", ""),
            request.POST.get("digit6", ""),
        ])

        correct_otp = request.session.get("otp")
        data = request.session.get("registration_data")

        if otp == correct_otp and data:
            # Prevent double creation
            if User.objects.filter(email=data['email']).exists():
                return redirect('Customer_Login')

            # Create unique username
            username = data['email'].split(
                '@')[0] + str(random.randint(1000, 9999))

            # Create the user after OTP verification
            user = User.objects.create(
                username=username,
                email=data['email'],
                password=make_password(data['password']),
                first_name=data['name']
            )

            UserProfile.objects.create(user=user, user_type='customer')

            Customer.objects.create(
                full_name=data['name'],
                email=data['email'],
                phone=data['phone'],
                address=data['address'],
                # optional: better not to store plaintext password
                password=data['password']
            )

            del request.session['otp']
            del request.session['registration_data']

            return redirect('Customer_Login')
        else:
            return render(request, 'auth_app/OTP_Verification.html', {
                'error': 'Invalid OTP. Please try again.'
            })

    return redirect('OTP_Verification')


def Customer_Email_Verification(request):
    return render(request, 'auth_app/Customer_Email_Verification.html')


def Technician_registration(request):
    return render(request, "auth_app/Technician_registration.html")


def Technician_register(request):
    if request.method == 'POST':
        name = request.POST.get('fullName')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirmPassword')

        if password != confirm_password:
            return render(request, 'auth_app/Technician_registration.html', {
                'error': 'Passwords do not match'
            })

        if User.objects.filter(email=email).exists():
            return render(request, 'auth_app/Technician_registration.html', {
                'error': 'Email is already registered'
            })

        otp = str(random.randint(100000, 999999))
        request.session['otp'] = otp
        request.session['technician_data'] = {
            'name': name,
            'email': email,
            'phone': phone,
            'address': address,
            'password': password
        }

        send_mail(
            subject='SewaMitra Technician OTP Verification',
            message=f'Hello {name},\n\nYour OTP code for technician registration is: {otp}\n\nDo not share it with anyone.',
            from_email='noreply@sewamitra.com',
            recipient_list=[email],
            fail_silently=False,
        )

        return redirect('Technician_OTP_Verification')
    else:
        return redirect('Technician_registration')


def Technician_OTP_Verification(request):
    return render(request, 'auth_app/Technician_OTP_Verification.html')


def verify_technician_otp(request):
    if request.method == "POST":
        otp = ''.join([
            request.POST.get("digit1", ""),
            request.POST.get("digit2", ""),
            request.POST.get("digit3", ""),
            request.POST.get("digit4", ""),
            request.POST.get("digit5", ""),
            request.POST.get("digit6", ""),
        ])

        correct_otp = request.session.get("otp")
        data = request.session.get("technician_data")

        if otp == correct_otp and data:
            user = User.objects.create(
                username=data['email'],
                email=data['email'],
                password=make_password(data['password']),
                first_name=data['name']
            )

            UserProfile.objects.create(user=user, user_type='technician')

            Technician.objects.create(
                full_name=data['name'],
                email=data['email'],
                phone=data['phone'],
                address=data['address'],
                # optional: better not to store plaintext password
                password=data['password']
            )

            del request.session['otp']
            del request.session['technician_data']
            return redirect('Technician_Login')
        else:
            return render(request, 'auth_app/Technician_OTP_Verification.html', {
                'error': 'Invalid OTP. Please try again.'
            })

    return redirect('Technician_OTP_Verification')


def Technician_Email_Verification(request):
    return render(request, 'auth_app/Technician_Email_Verification.html')


# Step 1: Send OTP to email for password reset
def customer_forgot_password_email(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        users = User.objects.filter(email=email)

        if not users.exists():
            return render(request, 'auth_app/Customer_Email_Verification.html', {
                'error': 'No user with this email.'
            })

        # Check if this email belongs to a Customer only
        for user in users:
            profile = UserProfile.objects.get(user=user)
            if profile.user_type == 'customer':
                otp = str(random.randint(100000, 999999))
                request.session['reset_otp'] = otp
                request.session['reset_email'] = email
                send_mail(
                    subject="SewaMitra Password Reset OTP",
                    message=f"Your OTP to reset your SewaMitra password is: {otp}",
                    from_email="noreply@sewamitra.com",
                    recipient_list=[email],
                    fail_silently=False,
                )
                return render(request, 'auth_app/Customer_Email_Verification.html', {
                    'otp_sent': True,
                    'email': email
                })

        return render(request, 'auth_app/Customer_Email_Verification.html', {
            'error': 'This email is not registered as a customer.'
        })

    return render(request, 'auth_app/Customer_Email_Verification.html', {
        'otp_sent': False
    })


# Step 2: Verify OTP and redirect to reset password form
def customer_reset_password_verify_otp(request):
    if request.method == 'POST':
        entered_otp = ''.join([
            request.POST.get('digit1', ''),
            request.POST.get('digit2', ''),
            request.POST.get('digit3', ''),
            request.POST.get('digit4', ''),
            request.POST.get('digit5', ''),
            request.POST.get('digit6', ''),
        ])

        correct_otp = request.session.get('reset_otp')
        email = request.session.get('reset_email')

        if entered_otp == correct_otp:
            # OTP matched; go to reset password form
            return redirect('customer_reset_password')
        else:
            # OTP did not match; stay on same page with error
            return render(request, 'auth_app/Customer_Email_Verification.html', {
                'otp_sent': True,
                'email': email,
                'error': 'Invalid OTP. Please try again.'
            })

    return redirect('customer_forgot_password_email')


# Step 3: Handle the password reset
def customer_reset_password(request):
    if request.method == 'POST':
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        if new_password != confirm_password:
            return render(request, 'auth_app/Customer_Reset_Password.html', {
                'error': 'Passwords do not match.'
            })

        email = request.session.get('reset_email')
        if not email:
            return redirect('customer_forgot_password_email')

        users = User.objects.filter(email=email)  # ✅ FIXED LINE
        for user in users:
            profile = UserProfile.objects.get(user=user)
            if profile.user_type == 'customer':
                user.password = make_password(new_password)
                user.save()

            # Cleanup
            request.session.pop('reset_otp', None)
            request.session.pop('reset_email', None)

            return redirect('Customer_Login')  # ✅ Redirect to login page
        else:
            return redirect('customer_forgot_password_email')

    return render(request, 'auth_app/Customer_Reset_Password.html')


# Step 1: Send OTP to email for password reset
def technician_forgot_password_email(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        users = User.objects.filter(email=email)

        if not users.exists():
            return render(request, 'auth_app/Technician_Email_Verification.html', {
                'error': 'No user with this email.'
            })

        # Check if this email belongs to a Technician only
        for user in users:
            profile = UserProfile.objects.get(user=user)
            if profile.user_type == 'technician':
                otp = str(random.randint(100000, 999999))
                request.session['technician_reset_otp'] = otp
                request.session['technician_reset_email'] = email
                send_mail(
                    subject="SewaMitra Technician Password Reset OTP",
                    message=f"Your OTP to reset your SewaMitra password is: {otp}",
                    from_email="noreply@sewamitra.com",
                    recipient_list=[email],
                    fail_silently=False,
                )
                return render(request, 'auth_app/Technician_Email_Verification.html', {
                    'otp_sent': True,
                    'email': email
                })

        return render(request, 'auth_app/Technician_Email_Verification.html', {
            'error': 'This email is not registered as a technician.'
        })

    return render(request, 'auth_app/Technician_Email_Verification.html', {
        'otp_sent': False
    })


# Step 2: Verify OTP and redirect to reset password form
def technician_reset_password_verify_otp(request):
    if request.method == 'POST':
        entered_otp = ''.join([
            request.POST.get('digit1', ''),
            request.POST.get('digit2', ''),
            request.POST.get('digit3', ''),
            request.POST.get('digit4', ''),
            request.POST.get('digit5', ''),
            request.POST.get('digit6', ''),
        ])

        correct_otp = request.session.get('technician_reset_otp')
        email = request.session.get('technician_reset_email')

        if entered_otp == correct_otp:
            return redirect('technician_reset_password')
        else:
            return render(request, 'auth_app/Technician_Email_Verification.html', {
                'otp_sent': True,
                'email': email,
                'error': 'Invalid OTP. Please try again.'
            })

    return redirect('technician_forgot_password_email')


# Step 3: Handle the password reset
def technician_reset_password(request):
    if request.method == 'POST':
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        if new_password != confirm_password:
            return render(request, 'auth_app/Technician_Reset_Password.html', {
                'error': 'Passwords do not match.'
            })

        email = request.session.get('technician_reset_email')
        if not email:
            return redirect('technician_forgot_password_email')

        users = User.objects.filter(email=email)
        for user in users:
            profile = UserProfile.objects.get(user=user)
            if profile.user_type == 'technician':
                user.password = make_password(new_password)
                user.save()

                # Cleanup
                request.session.pop('technician_reset_otp', None)
                request.session.pop('technician_reset_email', None)

                return redirect('Technician_Login')

        return redirect('technician_forgot_password_email')

    return render(request, 'auth_app/Technician_Reset_Password.html')


# To direct the customer to the "Customer_Post_Job.html" page
def Customer_Post_Job(request):
    return render(request, 'jobs/Customer_Post_Job.html')


def Technician_Create_Profile(request):
    return render(request, 'jobs/Technician_Create_Profile.html')


def about_us(request):
    return render(request, 'auth_app/About_Us.html')  # Note the path here


def contact_us(request):
    return render(request, 'auth_app/Contact_Us.html')  # Note the path here
