from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required, user_passes_test
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import ensure_csrf_cookie
from django.contrib import messages
from django.db.models import Q
from django.utils.http import url_has_allowed_host_and_scheme
from .models import User
from .forms import UserCreationForm, UserEditForm

@never_cache
@ensure_csrf_cookie
def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            next_url = request.GET.get('next') or request.POST.get('next') or 'dashboard'
            if not url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
                next_url = 'dashboard'
            return redirect(next_url)
    else:
        form = AuthenticationForm()
    
    response = render(request, 'accounts/login.html', {'form': form})
    response['X-LiteSpeed-Cache-Control'] = 'no-cache'
    return response

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def profile_view(request):
    return render(request, 'accounts/profile.html')

@login_required
@user_passes_test(lambda u: u.is_superuser, login_url='dashboard')
def manage_users_view(request):
    q = request.GET.get('q', '').strip()
    users_list = User.objects.all()
    if q:
        users_list = users_list.filter(
            Q(username__icontains=q) |
            Q(email__icontains=q) |
            Q(first_name__icontains=q) |
            Q(last_name__icontains=q)
        ).distinct()
        
    return render(request, 'accounts/manage_users.html', {'users_list': users_list, 'q': q})

@login_required
@user_passes_test(lambda u: u.is_superuser, login_url='dashboard')
def user_create_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f"User '{user.username}' created successfully.")
            return redirect('manage_users')
    else:
        form = UserCreationForm()
    return render(request, 'accounts/user_form.html', {'form': form, 'is_edit': False})

@login_required
@user_passes_test(lambda u: u.is_superuser, login_url='dashboard')
def user_edit_view(request, pk):
    target_user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        form = UserEditForm(request.POST, instance=target_user, current_user=request.user)
        if form.is_valid():
            # Guard to prevent demoting oneself if explicitly attempted
            is_admin_value = form.cleaned_data.get('is_admin')
            if target_user == request.user and not is_admin_value:
                messages.error(request, "You cannot revoke your own administrator privileges.")
                return redirect('manage_users')
            form.save()
            messages.success(request, f"User details for '{target_user.username}' updated successfully.")
            return redirect('manage_users')
    else:
        form = UserEditForm(instance=target_user, current_user=request.user)
    return render(request, 'accounts/user_form.html', {'form': form, 'is_edit': True, 'target_user': target_user})

@login_required
@user_passes_test(lambda u: u.is_superuser, login_url='dashboard')
def user_delete_view(request, pk):
    if request.method == 'POST':
        target_user = get_object_or_404(User, pk=pk)
        if target_user == request.user:
            messages.error(request, "You cannot delete your own admin account.")
        else:
            username = target_user.username
            target_user.delete()
            messages.success(request, f"User '{username}' deleted.")
    return redirect('manage_users')

@login_required
@user_passes_test(lambda u: u.is_superuser, login_url='dashboard')
def user_toggle_login_view(request, pk):
    if request.method == 'POST':
        target_user = get_object_or_404(User, pk=pk)
        if target_user == request.user:
            messages.error(request, "You cannot disable login access for yourself.")
        else:
            target_user.is_active = not target_user.is_active
            target_user.save()
            status_str = "enabled" if target_user.is_active else "disabled"
            messages.success(request, f"Login access for {target_user.username} has been {status_str}.")
    return redirect('manage_users')

@login_required
@user_passes_test(lambda u: u.is_superuser, login_url='dashboard')
def user_toggle_admin_view(request, pk):
    if request.method == 'POST':
        target_user = get_object_or_404(User, pk=pk)
        if target_user == request.user:
            messages.error(request, "You cannot revoke admin privileges for yourself.")
        else:
            target_user.is_superuser = not target_user.is_superuser
            target_user.is_staff = target_user.is_superuser
            target_user.save()
            role_str = "Administrator" if target_user.is_superuser else "User"
            messages.success(request, f"Access level for {target_user.username} set to {role_str}.")
    return redirect('manage_users')

@login_required
@user_passes_test(lambda u: u.is_superuser, login_url='dashboard')
def user_reset_password_view(request, pk):
    target_user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        new_password = request.POST.get('password', '').strip()
        if len(new_password) < 6:
            messages.error(request, "Password must be at least 6 characters.")
        else:
            target_user.set_password(new_password)
            target_user.save()
            messages.success(request, f"Password reset successfully for {target_user.username}.")
            return redirect('manage_users')
    return render(request, 'accounts/reset_password.html', {'target_user': target_user})
