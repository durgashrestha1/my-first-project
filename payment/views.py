
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import TechnicianSubscriptionForm
from .models import TechnicianSubscription


@login_required
def take_subscription(request):
    user = request.user
    admin_account_number = "0575751699961001"  # Fixed reference value

    # Prevent duplicate submission
    if TechnicianSubscription.objects.filter(technician=user).exists():
        messages.info(request, "You have already submitted a subscription request.")
        return redirect('technician_dashboard')

    if request.method == 'POST':
        form = TechnicianSubscriptionForm(request.POST, request.FILES)
        if form.is_valid():
            subscription = form.save(commit=False)
            subscription.technician = user
            subscription.total_amount = subscription.months * 200  # ₹200 per month
            subscription.save()
            messages.success(request, "Voucher uploaded. Await admin approval.")
            return redirect('technician_dashboard')
        else:
            messages.error(request, "Please correct the errors.")
    else:
        form = TechnicianSubscriptionForm()

    return render(request, 'payment/Technician_Take_Subscription.html', {
        'form': form,
        'admin_account_number': admin_account_number,
        'technician_name': user.username,
    })

#customer payment history
