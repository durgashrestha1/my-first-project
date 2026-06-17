from django.db import models
from django.contrib.auth.models import User
from django.contrib.auth import get_user_model

User = get_user_model()


class JobPost(models.Model):
    customer = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    description = models.TextField()
    preferred_date = models.DateField()
    preferred_time = models.TimeField()
    budget = models.DecimalField(max_digits=10, decimal_places=2)
    location = models.CharField(max_length=255)
    image = models.ImageField(upload_to='job_images/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    # ✅ New fields for assignment
    assigned_technician = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_jobs'
    )
    status = models.CharField(
        max_length=20,
        choices=[('posted', 'Posted'), ('ongoing', 'Ongoing'),
                 ('completed', 'Completed')],
        default='posted'
    )

    def __str__(self):
        return self.title


class JobApplication(models.Model):
    job = models.ForeignKey(
        JobPost, on_delete=models.CASCADE, related_name='applications')
    technician = models.ForeignKey(User, on_delete=models.CASCADE)
    applied_at = models.DateTimeField(auto_now_add=True)
    # Or Accepted/Rejected later
    status = models.CharField(max_length=50, default='Pending')

    def __str__(self):
        return f"{self.technician.username} applied for {self.job.title}"


class Skill(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class TechnicianProfile(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='technician_profile')
    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    address = models.CharField(max_length=255)

    # Extra fields entered manually
    skills = models.ManyToManyField(Skill)
    experience = models.TextField()
    current_location = models.CharField(max_length=255)
    preferred_location = models.CharField(max_length=255)
    profile_photo = models.ImageField(
        upload_to='technician_profiles/', blank=True, null=True)

    def __str__(self):
        return f"{self.full_name}"


# customer Activities-----------------
class JobInterest(models.Model):
    job = models.ForeignKey(JobPost, on_delete=models.CASCADE,
                            related_name='interested_technicians')
    technician = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('assigned', 'Assigned'),
            ('payment_pending', 'Payment Pending'),  # 🔹 new state
            ('completed', 'Completed'),
            ('rejected', 'Rejected')
        ],
        default='pending'
    )
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('job', 'technician')

    def __str__(self):
        return f"{self.technician.username} - {self.job.title} ({self.status})"


class Payment(models.Model):
    job_interest = models.OneToOneField(
        'JobInterest', on_delete=models.CASCADE, related_name='payment'
    )
    account_number = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    voucher = models.FileField(upload_to='payment_vouchers/')
    rating = models.PositiveSmallIntegerField(default=0)
    feedback = models.TextField(blank=True)
    is_verified = models.BooleanField(
        default=False)  # For technician verification
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment for {self.job_interest.job.title} by {self.job_interest.technician.username}"


class Feedback(models.Model):
    job_interest = models.OneToOneField(JobInterest, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField()
    feedback_text = models.TextField()
    feedback_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Feedback for {self.job_interest.job.title} by {self.job_interest.job.customer.username}"


# customer profile picture
class CustomerProfile(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='customer_profile'
    )
    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True, null=True)
    address = models.CharField(max_length=255, blank=True, null=True)
    profile_photo = models.ImageField(
        upload_to='customer_profiles/', blank=True, null=True
    )

    def __str__(self):
        return self.full_name
