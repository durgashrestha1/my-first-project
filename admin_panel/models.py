from django.contrib.auth.models import User
from django.db import models

# Create your models here.
from django.db import models


class SiteSettings(models.Model):
    logo = models.ImageField(upload_to='site_logo/', blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return "Site Settings"

    class Meta:
        verbose_name = "Site Setting"
        verbose_name_plural = "Site Settings"


# admin settings

#admin profile 
class AdminProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    picture = models.ImageField(
        upload_to='admin_profiles/', blank=True, null=True)

    def __str__(self):
        return self.user.username
