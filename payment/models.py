from django.db import models


from django.contrib.auth import get_user_model
User = get_user_model()


class TechnicianSubscription(models.Model):
    technician = models.OneToOneField(User, on_delete=models.CASCADE)
    months = models.PositiveIntegerField()
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    voucher_image = models.ImageField(upload_to='subscription_vouchers/')
    submitted_at = models.DateTimeField(auto_now_add=True)
    is_verified = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.technician.username} - {self.months} months"
