# from django.urls import path
# from . import views


from django.urls import path
from . import views


urlpatterns = [
    path('customer/post-job/', views.customer_post_job, name='customer_post_job'),
    path('technician/dashboard/', views.technician_dashboard,
         name='technician_dashboard'),
    path('technician/create-profile/', views.Technician_Create_Profile,
         name='technician_create_profile'),

    # Add this new URL pattern:
    path('customer/create-profile/', views.Technician_Create_Profile,
         name='technician_create_profile'),
    path('customer/dashboard/', views.Customer_Dashboard,
         name="Customer_Dashboard"),


    # for the activities(not final)
    path('customer/activities/', views.Customer_Activities,
         name='Customer_Activities'),
    # select technician from dropdown list
    path('customer/search-technicians/',
         views.search_technicians_by_skill, name='search_technicians'),
    path('customer/search-technicians/', views.search_technicians_by_skill,
         name='search_technicians_by_skill'),

    path('technician/profile/<int:technician_id>/',
         views.view_technician_profile_from_notification, name='view_technician_profile'),


    # other paths ...
    path('customer/assign-technician/<int:job_id>/<int:technician_id>/',
         views.assign_technician, name='assign_technician'),
    path('customer/reject-technician/<int:job_id>/<int:technician_id>/',
         views.reject_technician, name='reject_technician'),

    # ongoing job
    path('assign-technician/<int:job_id>/<int:technician_id>/',
         views.assign_technician, name='assign_technician'),
    path('customer/mark-completed/<int:job_id>/<int:technician_id>/',
         views.customer_mark_completed_job, name='mark_completed_job'),

    # technician Viewe Payment
    path('technician/view-payment/', views.technician_view_payment,
         name='technician_view_payment'),

    path('technician/verify-payment/<int:payment_id>/',
         views.verify_payment, name='technician_verify_payment'),
    # Technician applies for a job
    path('technician/apply-job/<int:job_id>/',
         views.apply_for_job, name='apply_for_job'),

    # technician view feedback
    path('technician/view-feedback/', views.view_technician_feedback,
         name='view_technician_feedback'),

    # technician settings page
    # auth_app/urls.py
    path('technician/settings/', views.technician_settings,
         name='technician_settings'),


    # profile picture
    path("customer/profile/", views.customer_create_profile,
         name="customer_create_profile"),

    # customer payment history
    path("customer/payment-history/", views.customer_payment_history,
         name="customer_payment_history"),
    # tecjnician completed jobs list
    path('technician/completed-jobs/', views.technician_completed_jobs,
         name='technician_completed_jobs'),

    # FOR LOGOUT
    path('logout/', views.user_logout, name='logout'),

    # for base
    path('technician/dashboard/', views.technician_dashboard,
         name='technician_dashboard'),
]
