from django.contrib.admin import AdminSite
from django.contrib.auth.models import User, Group
from django.urls import path
from django.http import HttpResponseRedirect

# Step 1: Create a custom AdminSite class


class MyAdminSite(AdminSite):
    # Override login to redirect to custom dashboard
    def login(self, request, extra_context=None):
        response = super().login(request, extra_context)
        if request.user.is_authenticated:
            # Redirect to your custom dashboard
            return HttpResponseRedirect('/dashboard/')
        return response


# Step 2: Create an instance of the custom AdminSite
custom_admin_site = MyAdminSite(name='myadmin')

# Step 3: Register models (User and Group for now)
custom_admin_site.register(User)
custom_admin_site.register(Group)

# (Optional) You can register more models from your app like this:
# from .models import YourModel
# custom_admin_site.register(YourModel)

