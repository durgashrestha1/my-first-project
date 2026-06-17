from django.urls import reverse
from django.utils import timezone
from django.http import HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.decorators import login_required
from jobs.models import JobInterest, JobPost
from .models import ChatRoom, Message

# ----------------notification-------------
from .models import ChatNotification
from jobs.models import TechnicianProfile



@login_required
def start_chat(request, job_id):
    job = get_object_or_404(JobPost, id=job_id)
    technician = request.user
    customer = job.customer

    # ✅ Ensure only technicians can apply
    if technician.role != "technician":
        return redirect("home")  # or raise PermissionDenied

    # ✅ Check if ChatRoom exists for this combination
    chatroom, created = ChatRoom.objects.get_or_create(
        technician=technician,
        customer=customer
    )

    # ✅ Avoid duplicate notifications for the same chatroom
    if not ChatNotification.objects.filter(
        customer=customer,
        technician=technician,
        job=job
    ).exists():
        ChatNotification.objects.create(
            customer=customer,
            technician=technician,
            job=job,
            is_read=False
        )

    # ✅ Record or update technician's interest in the job
    job_interest, created = JobInterest.objects.get_or_create(
        job=job,
        technician=technician,
        defaults={'status': 'pending'}
    )
    if not created:
        # If already exists, make sure status is still "pending"
        if job_interest.status != "pending":
            job_interest.status = "pending"
            job_interest.save()

    # ✅ Redirect technician to chat room
    url = reverse('chat_room', kwargs={'chatroom_id': chatroom.id})
    return redirect(f"{url}?job_id={job.id}")




@login_required
def chat_room(request, chatroom_id):
    chatroom = get_object_or_404(ChatRoom, id=chatroom_id)

    # Access control: only involved technician or customer can access
    if request.user != chatroom.technician and request.user != chatroom.customer:
        return redirect('technician_dashboard')  # Adjust redirect as needed
    
    job_id = request.GET.get('job_id') or request.POST.get('job_id')
    current_job = get_object_or_404(JobPost, id=job_id) if job_id else None

    if request.method == "POST":
        message_text = request.POST.get('message')
    

        if message_text:
            Message.objects.create(
                chatroom=chatroom,
                sender=request.user,
                content=message_text,
                timestamp=timezone.now(),
                related_job=current_job
            )

            base = reverse('chat_room', kwargs={'chatroom_id': chatroom_id})
            return redirect(f"{base}?job_id={job_id}" if job_id else base)
            # return redirect('chat_room', chatroom_id=chatroom_id)

    messages = Message.objects.filter(chatroom=chatroom).order_by('timestamp')

    return render(request, 'chat/chat_room.html', {
        'chatroom': chatroom,
        'messages': messages,
        'job_id': job_id,     
        'job': current_job,
    })


@login_required
def customer_chat_list(request):
    chatrooms = ChatRoom.objects.filter(customer=request.user).order_by('-id')

    chatroom_data = []
    for room in chatrooms:
        last_message = Message.objects.filter(
            chatroom=room).order_by('-timestamp').first()
        unread_count = Message.objects.filter(
            chatroom=room, is_read=False).exclude(sender=request.user).count()

        chatroom_data.append({
            'room': room,
            'last_message': last_message,
            'unread_count': unread_count
        })

    return render(request, 'chat/customer_chat_list.html', {
        'chatroom_data': chatroom_data
    })


@login_required
def start_chat_ajax(request, job_id):
    job = get_object_or_404(JobPost, id=job_id)
    technician = request.user
    customer = job.customer

    chatroom, created = ChatRoom.objects.get_or_create(
        technician=technician,
        customer=customer
    )

    return JsonResponse({'chatroom_id': chatroom.id, 'job_id': job.id})

@login_required
def chat_room_ajax(request, chatroom_id):
    chatroom = get_object_or_404(ChatRoom, id=chatroom_id)

    # Access control: only involved technician or customer can access
    if request.user != chatroom.technician and request.user != chatroom.customer:
        return HttpResponseForbidden("Not authorized")

    messages = Message.objects.filter(chatroom=chatroom).order_by('timestamp')

    # Render a minimal partial template with only chat messages and input form
    return render(request, 'chat/chat_room_partial.html', {
        'chatroom': chatroom,
        'messages': messages,
    })

@login_required
def chat_room_send_message(request, chatroom_id):
    if request.method != 'POST':
        return HttpResponseForbidden('Only POST allowed')

    chatroom = get_object_or_404(ChatRoom, id=chatroom_id)

    if request.user != chatroom.technician and request.user != chatroom.customer:
        return HttpResponseForbidden('Not authorized')

    message_text = request.POST.get('message')
    job_id = request.POST.get('job_id')  # Optional job reference
    related_job = None
    if job_id:
        related_job = get_object_or_404(JobPost, id=job_id)

    if message_text:
        Message.objects.create(
            chatroom=chatroom,
            sender=request.user,
            content=message_text,
            timestamp=timezone.now(),
            related_job=related_job
        )

    messages = Message.objects.filter(chatroom=chatroom).order_by('timestamp')
    return render(request, 'chat/messages_partial.html', {
        'messages': messages,
        'request': request,
    })


@login_required
def customer_chat_list_ajax(request):
    chatrooms = ChatRoom.objects.filter(customer=request.user).order_by('-id')

    chatroom_data = []
    for room in chatrooms:
        last_message = Message.objects.filter(chatroom=room).order_by('timestamp').first() 
        unread_count = Message.objects.filter(chatroom=room, is_read=False).exclude(sender=request.user).count() 
 
        chatroom_data.append({ 
            'room': room, 
            'last_message': last_message, 
            'unread_count': unread_count 
        }) 
 
    return render(request, 'chat/customer_chat_list.html', { 
        'chatroom_data': chatroom_data 
    }) 
