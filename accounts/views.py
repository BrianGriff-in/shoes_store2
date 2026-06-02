from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import User
from cart.views import transfer_guest_cart
from staff.models import Complaint

def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            transfer_guest_cart(request, user)
            return redirect('home')
        messages.error(request, 'Invalid username or password')
    return render(request, 'accounts/login.html')

def register_view(request):
    if request.user.is_authenticated:
        return redirect('profile')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        confirm = request.POST.get('confirm_password')
        if password != confirm:
            messages.error(request, 'Passwords do not match')
            return render(request, 'accounts/register.html')
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken')
            return render(request, 'accounts/register.html')
        User.objects.create_user(username=username, password=password, auth_provider='local')
        messages.success(request, 'Account created, please login')
        return redirect('login')
    return render(request, 'accounts/register.html')

def logout_view(request):
    logout(request)
    return redirect('login')

def forgot_password_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        new_password = request.POST.get('new_password')
        confirm = request.POST.get('confirm_password')
        try:
            user = User.objects.get(username=username)
            if new_password != confirm:
                messages.error(request, 'Passwords do not match')
            else:
                user.set_password(new_password)
                user.save()
                messages.success(request, 'Password reset, please login')
                return redirect('login')
        except User.DoesNotExist:
            messages.error(request, 'Username not found')
    return render(request, 'accounts/forgot_password.html')

@login_required
def profile_view(request):
    return render(request, 'accounts/profile.html')

@login_required
def delete_account_view(request):
    if request.method == 'POST':
        request.user.delete()
        logout(request)
        messages.success(request, 'Account deleted')
        return redirect('login')
    return render(request, 'accounts/delete_account.html')

# user's complaints
def complaint_list(request):
    if not request.user.is_authenticated:
        return redirect('login')
    complaints = Complaint.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'accounts/complaint_list.html', {'complaints': complaints})

def complaint_create(request):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.method == 'POST':
        message = request.POST.get('message', '').strip()
        if message:
            Complaint.objects.create(user=request.user, message=message)
            messages.success(request, 'Complaint submitted.')
        return redirect('complaint_list')
    return render(request, 'accounts/complaint_create.html')