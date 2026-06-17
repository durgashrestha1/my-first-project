
# Make sure this app exists and is installed
from django.shortcuts import get_object_or_404, redirect
from payment.models import TechnicianSubscription
from jobs.models import CustomerProfile, TechnicianProfile
# Make sure this app exists and is installed
from payment.models import TechnicianSubscription
from jobs.models import JobPost, JobInterest
from auth_app.models import Customer
from django.contrib.auth.decorators import user_passes_test
import matplotlib.pyplot as plt
from docx.shared import Inches
from docx import Document
from django.http import HttpResponse
from urllib.request import urlopen
from io import BytesIO
from jobs.models import JobPost, JobInterest, CustomerProfile, TechnicianProfile
from jobs.models import CustomerProfile, JobInterest, TechnicianProfile, JobPost, JobApplication
from jobs.models import CustomerProfile
from auth_app.models import Customer
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from jobs.models import JobPost
from auth_app.models import Customer
from jobs.models import JobPost  # import your JobPost model
from jobs.models import CustomerProfile, TechnicianProfile
from admin_panel.models import SiteSettings
from django.shortcuts import redirect
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.db.models import Sum
from payment.models import TechnicianSubscription
from admin_panel.models import AdminProfile, SiteSettings
from auth_app.models import Customer, Technician


# Admin Login View


def admin_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')  # Not email
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None and user.is_staff:
            login(request, user)
            return redirect('admin_dashboard')
        else:
            return render(request, 'admin_panel/Admin_Login.html', {
                'error': 'Invalid credentials or unauthorized access.'
            })

    return render(request, 'admin_panel/Admin_Login.html')

# Admin Dashboard View (only staff can access)


@user_passes_test(lambda u: u.is_staff)
def admin_dashboard(request):
    return render(request, 'admin_panel/Admin_Dashboard.html')

# Logout View


def admin_logout(request):
    logout(request)
    return redirect('admin_login')


@user_passes_test(lambda u: u.is_staff)
def admin_settings(request):
    profile = AdminProfile.objects.filter(user=request.user).first()
    site_settings = SiteSettings.objects.first()
    context = {
        'profile': profile,
        'site_logo_url': site_settings.logo.url if site_settings and site_settings.logo else '',
    }
    return render(request, 'admin_panel/Admin_Settings.html', context)


def view_technician_subscriptions(request):
    return render(request, 'admin_panel/View_Technician_subscription.html')


def view_technician_subscriptions(request):
    subscriptions = TechnicianSubscription.objects.all()

    subscription_data = []
    for sub in subscriptions:
        profile = None
        try:
            profile = TechnicianProfile.objects.get(user=sub.technician)
        except TechnicianProfile.DoesNotExist:
            pass  # No profile created yet

        subscription_data.append({
            'subscription': sub,
            'profile': profile
        })

    return render(request, 'admin_panel/View_Technician_subscription.html', {
        'subscription_data': subscription_data
    })


def view_voucher(request, sub_id):
    subscription = get_object_or_404(TechnicianSubscription, id=sub_id)
    return render(request, 'admin_panel/view_voucher.html', {'subscription': subscription})


def verify_voucher(request, sub_id):
    print(f"Received POST to verify subscription ID {sub_id}")
    subscription = get_object_or_404(TechnicianSubscription, id=sub_id)
    subscription.is_verified = True
    subscription.save()
    return redirect('view_technician_subscriptions')


@user_passes_test(lambda u: u.is_staff)
def admin_dashboard(request):
    total_customers = Customer.objects.count()
    total_technicians = TechnicianProfile.objects.count()
    active_subscriptions = TechnicianSubscription.objects.filter(
        is_verified=True).count()

    # ✅ Calculate total revenue from verified subscriptions
    total_revenue = TechnicianSubscription.objects.filter(is_verified=True).aggregate(
        Sum('total_amount')
    )['total_amount__sum'] or 0

    data_summary = {
        'total_customers': total_customers,
        'total_technicians': total_technicians,
        'active_subscriptions': active_subscriptions,
        'total_revenue': float(total_revenue),
    }

    return render(request, 'admin_panel/Admin_Dashboard.html', {
        'total_customers': total_customers,
        'total_technicians': total_technicians,
        'active_subscriptions': active_subscriptions,
        'total_revenue': total_revenue,
        'data_summary': data_summary
    })


# for user details

# admin_panel/views.py

# admin_panel/views.py


@user_passes_test(lambda u: u.is_staff)
def admin_user_details(request):
    selected_role = request.GET.get('role', '')
    users = []

    # Fetch users based on role
    if selected_role == 'customer':
        users = Customer.objects.all()
        for user in users:
            # Attach CustomerProfile data if exists, but keep Customer fields if not
            try:
                profile = CustomerProfile.objects.get(user__email=user.email)
                user.profile_photo = profile.profile_photo
                user.phone = profile.phone if profile.phone else user.phone
                user.address = profile.address if profile.address else user.address
            except CustomerProfile.DoesNotExist:
                user.profile_photo = None
                # Keep original user.phone and user.address from Customer model

            # Count jobs posted by this customer
            try:
                user.jobs_posted = JobPost.objects.filter(
                    customer__email=user.email).count()
            except Exception:
                user.jobs_posted = 0

    elif selected_role == 'technician':
        users = TechnicianProfile.objects.all()
        for user in users:
            technician_user = user.user  # Related User instance
            user.profile_photo = getattr(user, 'profile_photo', None)
            user.applied_jobs_count = JobInterest.objects.filter(
                technician=technician_user).count()
            user.assigned_jobs_count = JobPost.objects.filter(
                assigned_technician=technician_user,
                status__in=['ongoing', 'completed']
            ).count()
            user.completed_jobs_count = JobInterest.objects.filter(
                technician=technician_user,
                status='completed'
            ).count()

    # System-wide summary stats
    total_customers = Customer.objects.count()
    total_technicians = TechnicianProfile.objects.count()
    active_subscriptions = TechnicianSubscription.objects.filter(
        is_verified=True).count()
    total_revenue = TechnicianSubscription.objects.filter(is_verified=True).aggregate(
        Sum('total_amount')
    )['total_amount__sum'] or 0

    data_summary = {
        'total_customers': total_customers,
        'total_technicians': total_technicians,
        'active_subscriptions': active_subscriptions,
        'total_revenue': float(total_revenue),
    }

    context = {
        'selected_role': selected_role,
        'users': users,
        'is_customer': selected_role == 'customer',
        'is_technician': selected_role == 'technician',
        'total_customers': total_customers,
        'total_technicians': total_technicians,
        'active_subscriptions': active_subscriptions,
        'total_revenue': total_revenue,
        'data_summary': data_summary,  # For charts if needed
    }

    return render(request, 'admin_panel/User_Details.html', context)


# @user_passes_test(lambda u: u.is_staff)
# def admin_user_details(request):
#     selected_role = request.GET.get('role', '')
#     users = []

#     # Fetch users based on role
#     if selected_role == 'customer':
#         users = Customer.objects.all()
#         for user in users:
#             # Attach CustomerProfile data if exists
#             try:
#                 profile = CustomerProfile.objects.get(user__email=user.email)
#                 user.profile_photo = profile.profile_photo
#                 if profile.phone:
#                     user.phone = profile.phone
#                 if profile.address:
#                     user.address = profile.address
#             except CustomerProfile.DoesNotExist:
#                 user.profile_photo = None

#             # Count jobs posted by this customer
#             # Count jobs posted by this customer
#             try:
#                 user.jobs_posted = JobPost.objects.filter(customer=user).count()
#             except Exception:
#                 user.jobs_posted = 0

#     elif selected_role == 'technician':
#         users = TechnicianProfile.objects.all()
#         for user in users:
#             technician_user = user.user  # Related User instance
#             user.profile_photo = getattr(user, 'profile_photo', None)
#             user.applied_jobs_count = JobInterest.objects.filter(
#                 technician=technician_user).count()
#             user.assigned_jobs_count = JobPost.objects.filter(
#                 assigned_technician=technician_user,
#                 status__in=['ongoing', 'completed']
#             ).count()
#             user.completed_jobs_count = JobInterest.objects.filter(
#                 technician=technician_user,
#                 status='completed'
#             ).count()

#     # ✅ Add system-wide summary stats
#     total_customers = Customer.objects.count()
#     total_technicians = Technician.objects.count()
#     active_subscriptions = TechnicianSubscription.objects.filter(
#         is_verified=True).count()
#     total_revenue = TechnicianSubscription.objects.filter(is_verified=True).aggregate(
#         Sum('total_amount')
#     )['total_amount__sum'] or 0

#     data_summary = {
#         'total_customers': total_customers,
#         'total_technicians': total_technicians,
#         'active_subscriptions': active_subscriptions,
#         'total_revenue': float(total_revenue),
#     }

#     context = {
#         'selected_role': selected_role,
#         'users': users,
#         'is_customer': selected_role == 'customer',
#         'is_technician': selected_role == 'technician',
#         'total_customers': total_customers,
#         'total_technicians': total_technicians,
#         'active_subscriptions': active_subscriptions,
#         'total_revenue': total_revenue,
#         'data_summary': data_summary,  # For charts if needed
#     }

#     return render(request, 'admin_panel/User_Details.html', context)


@login_required
def export_users_to_word(request):
    # Fetch all users
    customers = CustomerProfile.objects.all()
    technicians = TechnicianProfile.objects.all()

    # System summary
    total_customers = Customer.objects.count()
    total_technicians = Technician.objects.count()
    active_subscriptions = TechnicianSubscription.objects.filter(
        is_verified=True).count()
    total_revenue = TechnicianSubscription.objects.filter(is_verified=True).aggregate(
        Sum('total_amount')
    )['total_amount__sum'] or 0

    # Create Word document
    doc = Document()
    doc.add_heading('System & User Details Report', 0)

    # Add system summary
    doc.add_heading('System Summary', level=1)
    doc.add_paragraph(f"Total Customers: {total_customers}")
    doc.add_paragraph(f"Total Technicians: {total_technicians}")
    doc.add_paragraph(f"Active Subscriptions: {active_subscriptions}")
    doc.add_paragraph(f"Total Revenue: रु {total_revenue}")

    # Generate dynamic charts
    doc.add_heading('Charts', level=1)

    # Bar chart
    labels = ['Customers', 'Technicians', 'Active Subscriptions']
    values = [total_customers, total_technicians, active_subscriptions]

    plt.figure(figsize=(6, 4))
    plt.bar(labels, values, color=['skyblue', 'orange', 'green'])
    plt.title('System Stats Overview')
    plt.ylabel('Count')

    chart_stream = BytesIO()
    plt.savefig(chart_stream, format='png')
    plt.close()
    chart_stream.seek(0)
    doc.add_picture(chart_stream, width=Inches(4))
    doc.add_paragraph("System Stats Overview")

    # Pie chart
    labels = ['Customers', 'Technicians']
    sizes = [total_customers, total_technicians]

    plt.figure(figsize=(6, 4))
    plt.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=140)
    plt.title('Customer vs Technician Distribution')

    chart_stream2 = BytesIO()
    plt.savefig(chart_stream2, format='png')
    plt.close()
    chart_stream2.seek(0)
    doc.add_picture(chart_stream2, width=Inches(4))
    doc.add_paragraph("Customer vs Technician Distribution")

    # Add Customer Table with profile photos
    doc.add_heading('Customers', level=1)
    table_c = doc.add_table(rows=1, cols=6)
    table_c.style = 'LightShading-Accent1'
    hdr_cells = table_c.rows[0].cells
    hdr_cells[0].text = 'Profile'
    hdr_cells[1].text = 'Full Name'
    hdr_cells[2].text = 'Email'
    hdr_cells[3].text = 'Phone'
    hdr_cells[4].text = 'Address'
    hdr_cells[5].text = 'Jobs Posted'

    for user in customers:
        row_cells = table_c.add_row().cells
        # Profile photo
        if user.profile_photo:
            try:
                image_stream = BytesIO(urlopen(user.profile_photo.url).read())
                row_cells[0].paragraphs[0].add_run().add_picture(
                    image_stream, width=Inches(0.8))
            except:
                row_cells[0].text = 'No Image'
        else:
            row_cells[0].text = 'No Image'

        row_cells[1].text = user.full_name
        row_cells[2].text = user.email
        row_cells[3].text = user.phone or '-'
        row_cells[4].text = user.address or '-'
        row_cells[5].text = str(getattr(user, 'jobs_posted', 0))

    # Add Technician Table with profile photos
    doc.add_heading('Technicians', level=1)
    table_t = doc.add_table(rows=1, cols=9)
    table_t.style = 'LightShading-Accent1'
    hdr_cells = table_t.rows[0].cells
    hdr_cells[0].text = 'Profile'
    hdr_cells[1].text = 'Full Name'
    hdr_cells[2].text = 'Email'
    hdr_cells[3].text = 'Phone'
    hdr_cells[4].text = 'Address'
    hdr_cells[5].text = 'Skills'
    hdr_cells[6].text = 'Experience'
    hdr_cells[7].text = 'Current Location'
    hdr_cells[8].text = 'Preferred Location'

    for user in technicians:
        row_cells = table_t.add_row().cells
        # Profile photo
        if user.profile_photo:
            try:
                image_stream = BytesIO(urlopen(user.profile_photo.url).read())
                row_cells[0].paragraphs[0].add_run().add_picture(
                    image_stream, width=Inches(0.8))
            except:
                row_cells[0].text = 'No Image'
        else:
            row_cells[0].text = 'No Image'

        row_cells[1].text = user.full_name
        row_cells[2].text = user.email
        row_cells[3].text = user.phone or '-'
        row_cells[4].text = user.address or '-'
        skills = ', '.join([skill.name for skill in user.skills.all()])
        row_cells[5].text = skills or '-'
        row_cells[6].text = str(user.experience or '-')
        row_cells[7].text = str(user.current_location or '-')
        row_cells[8].text = str(user.preferred_location or '-')

    # Return Word file
    f = BytesIO()
    doc.save(f)
    f.seek(0)
    response = HttpResponse(f.read(
    ), content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
    response['Content-Disposition'] = 'attachment; filename=User_Report.docx'
    return response


def delete_customer(request, user_id):
    if request.method == "POST":
        customer = get_object_or_404(
            Customer, id=user_id)  # Use Customer, not User
        customer.delete()
        messages.success(request, "Customer deleted successfully.")
    return redirect('user_details')


@user_passes_test(lambda u: u.is_staff)
def delete_technician(request, user_id):
    if request.method == "POST":
        user = get_object_or_404(User, id=user_id)
        user.delete()
        messages.success(request, "Technician deleted successfully.")
    return redirect('user_details')  # Make sure this matches your URL name


@login_required
def export_users_to_excel(request):
    role = request.GET.get('role')

    if role == "customer":
        users = CustomerProfile.objects.all()
    elif role == "technician":
        users = TechnicianProfile.objects.all()
    else:
        messages.error(request, "Please select a role to export.")
        return redirect('admin_user_details')

    import openpyxl
    from django.http import HttpResponse

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = role.capitalize()

    if role == "customer":
        ws.append(["Full Name", "Email", "Phone", "Address", "Jobs Posted"])
        for user in users:
            ws.append([
                user.full_name,
                user.email,
                user.phone,
                user.address,
                # in case field doesn't exist
                getattr(user, 'jobs_posted', '-')
            ])
    elif role == "technician":
        ws.append(["Full Name", "Email", "Phone", "Address", "Skills",
                  "Experience", "Current Location", "Preferred Location"])
        for user in users:
            skills = ", ".join([skill.name for skill in user.skills.all()])
            ws.append([
                user.full_name,
                user.email,
                user.phone,
                user.address,
                skills,
                getattr(user, 'experience', '-'),
                getattr(user, 'current_location', '-'),
                getattr(user, 'preferred_location', '-'),
            ])

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename={role}_users.xlsx'
    wb.save(response)
    return response


# admin settings


def upload_logo(request):
    if request.method == 'POST' and request.FILES.get('logo'):
        logo = request.FILES['logo']
        # get_or_create ensures a settings record exists
        settings, created = SiteSettings.objects.get_or_create(id=1)
        settings.logo = logo
        settings.save()
        messages.success(request, "Logo updated successfully!")
    else:
        messages.error(request, "Please upload a valid logo image.")

    return redirect('admin_settings')


@login_required
def upload_profile_picture(request):
    if request.method == 'POST' and request.FILES.get('profile_picture'):
        profile_picture = request.FILES['profile_picture']

        # get_or_create ensures a profile exists
        profile, created = AdminProfile.objects.get_or_create(
            user=request.user)
        profile.picture = profile_picture
        profile.save()

        messages.success(request, "Profile picture updated successfully!")

    return redirect('admin_settings')
