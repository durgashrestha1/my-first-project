from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.admin_login, name='admin_login'),
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('logout/', views.admin_logout, name='admin_logout'),
    path('settings/', views.admin_settings, name='admin_settings'),
    path('view-technician-subscriptions/', views.view_technician_subscriptions,
         name='view_technician_subscriptions'),
    path('subscriptions/', views.view_technician_subscriptions,
         name='view_technician_subscriptions'),
    path('view-subscriptions/', views.view_technician_subscriptions,
         name='view_technician_subscriptions'),
    path('verify-subscription/<int:sub_id>/',
         views.verify_voucher, name='verify_voucher'),
    path('view-voucher/<int:sub_id>/', views.view_voucher, name='view_voucher'),
    path('upload-logo/', views.upload_logo, name='upload_logo'),


    # for user details
    path('user-details/', views.admin_user_details, name='user_details'),

    path('delete-customer/<int:user_id>/',
         views.delete_customer, name='delete_customer'),

    path('delete-technician/<int:user_id>/',
         views.delete_technician, name='delete_technician'),




    path('user-details/', views.admin_user_details, name='admin_user_details'),
    path('export-users/', views.export_users_to_excel,
         name='export_users_to_excel'),


    # admin settings
    path('settings/', views.admin_settings, name='admin_settings'),
    path('upload-logo/', views.upload_logo, name='upload_logo'),
    path('upload-profile/', views.upload_profile_picture,
         name='upload_profile_picture'),

    path('export-users-word/', views.export_users_to_word,
         name='export_users_to_word'),


]

# from django.urls import path
# from . import views

# urlpatterns = [
#     path('login/', views.admin_login, name='admin_login'),
#     path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
#     path('logout/', views.admin_logout, name='admin_logout'),
#     path('settings/', views.admin_settings, name='admin_settings'),
#     path('view-technician-subscriptions/', views.view_technician_subscriptions,
#          name='view_technician_subscriptions'),

#     path('subscriptions/', views.view_technician_subscriptions, name='view_technician_subscriptions'),
#     path('view-subscriptions/', views.view_technician_subscriptions, name='view_technician_subscriptions'),
#      path('verify-subscription/<int:sub_id>/', views.verify_voucher, name='verify_voucher'),
#      path('view-voucher/<int:sub_id>/', views.view_voucher, name='view_voucher'),


# ]
