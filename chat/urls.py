from django.urls import path
from . import views

urlpatterns = [
    # existing start_chat URL
    path('start/<int:job_id>/', views.start_chat, name='start_chat'),

    # new chat room URL
    path('room/<int:chatroom_id>/', views.chat_room, name='chat_room'),
    path('customer/messages/', views.customer_chat_list, name='customer_chat_list'),
    path('room/<int:chatroom_id>/ajax/', views.chat_room_ajax, name='chat_room_ajax'),
    path('room/<int:chatroom_id>/send/', views.chat_room_send_message, name='chat_room_send_message'),
    path('start_ajax/<int:job_id>/', views.start_chat_ajax, name='start_chat_ajax'),
    path('chat/list/ajax/', views.customer_chat_list_ajax,name='customer_chat_list_ajax'),
]
