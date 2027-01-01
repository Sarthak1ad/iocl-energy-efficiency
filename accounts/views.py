"""Authentication and Admin user/role management views."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.shortcuts import redirect, render

from accounts.models import UserProfile, is_portal_admin


@login_required
@user_passes_test(is_portal_admin, login_url="/")
def user_management_view(request):
    """Allow ADMIN users to create users and update USER/ADMIN roles."""
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "create_user":
            username = (request.POST.get("username") or "").strip()
            password = request.POST.get("password") or ""
            role = request.POST.get("role") or UserProfile.ROLE_USER
            if not username or not password:
                messages.error(request, "Username and password are required.")
            elif User.objects.filter(username=username).exists():
                messages.error(request, f"User '{username}' already exists.")
            else:
                new_user = User.objects.create_user(username=username, password=password)
                if role == UserProfile.ROLE_ADMIN:
                    new_user.is_staff = True
                    new_user.save(update_fields=["is_staff"])
                UserProfile.objects.create(user=new_user, role=role)
                messages.success(request, f"Created {role} account '{username}'.")
            return redirect("accounts:user_management")

        if action == "update_role":
            user_id = request.POST.get("user_id")
            new_role = request.POST.get("role")
            target = User.objects.filter(id=user_id).first()
            if target and new_role in (UserProfile.ROLE_USER, UserProfile.ROLE_ADMIN):
                profile, _ = UserProfile.objects.get_or_create(user=target)
                profile.role = new_role
                profile.save(update_fields=["role"])
                target.is_staff = new_role == UserProfile.ROLE_ADMIN
                target.save(update_fields=["is_staff"])
                messages.success(request, f"Updated role for '{target.username}' to {new_role}.")
            return redirect("accounts:user_management")

        if action == "toggle_active":
            user_id = request.POST.get("user_id")
            target = User.objects.filter(id=user_id).first()
            if target and target != request.user:
                target.is_active = not target.is_active
                target.save(update_fields=["is_active"])
                state = "activated" if target.is_active else "deactivated"
                messages.success(request, f"Account '{target.username}' {state}.")
            return redirect("accounts:user_management")

    users = User.objects.select_related("profile").order_by("username")
    return render(
        request,
        "accounts/user_management.html",
        {
            "users": users,
            "is_admin": True,
            "active_nav": "user_management",
        },
    )
