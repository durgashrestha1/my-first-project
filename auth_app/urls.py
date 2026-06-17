from django.contrib import admin
from django.urls import path
from auth_app import views

urlpatterns = [
    #  Home page
    path('', views.home, name="home"),
    path('about/', views.about_us, name='about_us'),
    path('contact/', views.contact_us, name='contact_us'),

    #  Customer Registration & Login
    path('customer/registration/', views.Customer_registration,
         name="Customer_registration"),
    path('customer/register/', views.Customer_register, name="Customer_register"),
    path('customer/login/', views.Customer_Login, name="Customer_Login"),
#     path('customer/dashboard/', views.Customer_Dashboard,
#          name="Customer_Dashboard"),
    path('customer/otp/', views.OTP_Verification, name="OTP_Verification"),
    path('customer/verify-otp/', views.verify_customer_otp,
         name="verify_customer_otp"),
    path('customer/email-verification/', views.Customer_Email_Verification,
         name='Customer_Email_Verification'),
    path('customer/forgot-password/', views.customer_forgot_password_email,
         name='customer_forgot_password_email'),
    path('customer/reset-password/verify-otp/', views.customer_reset_password_verify_otp,
         name='customer_reset_password_verify_otp'),
    path('customer/reset-password/', views.customer_reset_password,
         name='customer_reset_password'),

    # customer dashboard Post job
    path('customer/post-job/', views.Customer_Post_Job, name='customer_post_job'),

    #  Technician Registration & Login
    path('technician/registration/', views.Technician_registration,
         name="Technician_registration"),
    path('technician/register/', views.Technician_register,
         name="Technician_register"),
    path('technician/login/', views.Technician_Login, name="Technician_Login"),
    # path('technician/dashboard/', views.Technician_Dashboard, name="Technician_Dashboard"),
    path('technician/otp/', views.Technician_OTP_Verification,
         name="Technician_OTP_Verification"),
    path('technician/verify-otp/', views.verify_technician_otp,
         name="verify_technician_otp"),
    path('technician/email-verification/', views.Technician_Email_Verification,
         name='Technician_Email_Verification'),
    path('technician/forgot-password/', views.technician_forgot_password_email,
         name='technician_forgot_password_email'),
    path('technician/reset-password/verify-otp/', views.technician_reset_password_verify_otp,
         name='technician_reset_password_verify_otp'),
    path('technician/reset-password/', views.technician_reset_password,
         name='technician_reset_password'),

]
