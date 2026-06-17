from jobs.models import JobPost
from django.db import models
from django.contrib.auth.models import User
from jobs.models import JobPost  # adjust import if needed

class ChatRoom(models.Model):
    technician = models.ForeignKey(
        User, related_name='technician_chatrooms', on_delete=models.CASCADE)
    customer = models.ForeignKey(
        User, related_name='customer_chatrooms', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('technician', 'customer')   # 🚀 only one room per pair

    def __str__(self):
        return f"ChatRoom between {self.technician.username} and {self.customer.username}"


# class ChatRoom(models.Model):
#     job = models.ForeignKey(JobPost, on_delete=models.CASCADE)
#     technician = models.ForeignKey(
#         User, related_name='technician_chatrooms', on_delete=models.CASCADE)
#     customer = models.ForeignKey(
#         User, related_name='customer_chatrooms', on_delete=models.CASCADE)
#     created_at = models.DateTimeField(auto_now_add=True)

#     class Meta:
#         unique_together = ('job', 'technician', 'customer')

#     def __str__(self):
#         return f"ChatRoom for Job '{self.job.title}' between {self.technician.username} and {self.customer.username}"


class Message(models.Model):
    chatroom = models.ForeignKey(
        ChatRoom, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    related_job = models.ForeignKey(
        JobPost, null=True, blank=True, on_delete=models.SET_NULL
    )  # ✅ optional job reference

    def __str__(self):
        return f"Message from {self.sender.username} at {self.timestamp}"



# class Message(models.Model):
#     chatroom = models.ForeignKey(
#         ChatRoom, on_delete=models.CASCADE, related_name='messages')
#     sender = models.ForeignKey(User, on_delete=models.CASCADE)
#     content = models.TextField()
#     timestamp = models.DateTimeField(auto_now_add=True)
#     is_read = models.BooleanField(default=False)

#     def __str__(self):
#         return f"Message from {self.sender.username} at {self.timestamp}"


# ----------notification-------------------


class ChatNotification(models.Model):
    customer = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='chat_notifications')
    technician = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='sent_chat_notifications')
    job = models.ForeignKey(JobPost, on_delete=models.CASCADE)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Notification from {self.technician.username} to {self.customer.username} for job '{self.job.title}'"
