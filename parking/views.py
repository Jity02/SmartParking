from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.utils import timezone

from .forms import RegisterForm, EmailForm, OTPForm, NewPasswordForm
from .models import ParkingStatus, PasswordResetOTP
from controlpanel.models import SlotControl

import random


# ===============================
# HOME PAGE (Login Required)
# ===============================
@login_required
def home(request):
    slots = ParkingStatus.objects.all()
    total = slots.count()
    occupied = slots.filter(status="occupied").count()
    available = total - occupied
    return render(request, "parking/home.html", {
        "total_slots": total,
        "available_slots": available,
        "occupied_slots": occupied,
    })


# ===============================
# REGISTER VIEW
# ===============================
def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Registration successful! Please login.")
            return redirect("login")
    else:
        form = RegisterForm()

    return render(request, "parking/register.html", {"form": form})


# ===============================
# LOGIN VIEW
# ===============================
# ===============================
# LOGIN VIEW (ROLE BASED)
# ===============================
from django.contrib.auth import authenticate, login

def user_login(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)

            # 🔥 Role-based redirect
            if user.is_staff:
                return redirect("admin_dashboard")  # Admin Panel
            else:
                return redirect("home")  # User Home (then navigate to Dashboard, Support, etc.)

        else:
            messages.error(request, "Invalid username or password.")

    else:
        form = AuthenticationForm()

    return render(request, "parking/login.html", {"form": form})


# ===============================
# DASHBOARD VIEW (Login Required)
# ===============================
@login_required
def dashboard(request):

    slots = ParkingStatus.objects.select_related("control").all().order_by("floor", "slot")

    # Ensure every slot has control object
    for slot in slots:
        SlotControl.objects.get_or_create(slot=slot)

    total = slots.count()
    occupied = slots.filter(status="occupied").count()
    available = total - occupied

    # Group slots by floor for map view
    from collections import defaultdict
    floors_map = defaultdict(list)
    for s in slots:
        floors_map[s.floor].append(s)

    context = {
        "slots": slots,
        "floors_map": dict(floors_map),
        "total": total,
        "available": available,
        "occupied": occupied,
    }

    return render(request, "parking/dashboard.html", context)


# ===============================
# DASHBOARD API (for AJAX refresh)
# ===============================
from django.http import JsonResponse

@login_required
def dashboard_api(request):
    """Returns JSON for dynamic dashboard refresh without page reload."""
    slots = ParkingStatus.objects.select_related("control").all().order_by("floor", "slot")

    for slot in slots:
        SlotControl.objects.get_or_create(slot=slot)

    total = slots.count()
    occupied = slots.filter(status="occupied").count()
    available = total - occupied

    slots_data = []
    for s in slots:
        try:
            control = s.control
            if control.maintenance_mode:
                slot_type = "maintenance"
            elif control.is_locked:
                slot_type = "locked"
            else:
                slot_type = s.status or "empty"
        except Exception:
            slot_type = s.status or "empty"

        slots_data.append({
            "id": s.id,
            "slot": s.slot,
            "floor": s.floor,
            "status": s.status,
            "slot_type": slot_type,
        })

    floors_map = {}
    for s in slots:
        if s.floor not in floors_map:
            floors_map[s.floor] = []
        try:
            c = s.control
            if c.maintenance_mode: slot_type = "maintenance"
            elif c.is_locked: slot_type = "locked"
            else: slot_type = s.status or "empty"
        except Exception:
            slot_type = s.status or "empty"
        floors_map[s.floor].append({"slot": s.slot, "type": slot_type})

    return JsonResponse({
        "total": total,
        "available": available,
        "occupied": occupied,
        "slots": slots_data,
        "floors_map": floors_map,
    })


# ===============================
# DELETE ACCOUNT
# ===============================
from django.views.decorators.http import require_POST

@login_required
def delete_account(request):
    if request.method == "POST":
        user = request.user
        user.delete()
        messages.success(request, "Your account has been deleted successfully.")
        return redirect("login")

    return render(request, "parking/delete_account_confirm.html")


# =====================================================
# PASSWORD RESET STEP 1 — SEND OTP
# =====================================================
def password_reset_request(request):
    if request.method == "POST":
        form = EmailForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data["email"]

            try:
                user = User.objects.get(email=email)

                # Delete old OTPs
                PasswordResetOTP.objects.filter(user=user).delete()

                otp = str(random.randint(100000, 999999))

                PasswordResetOTP.objects.create(user=user, otp=otp)

                send_mail(
                    subject="Smart Parking Password Reset OTP",
                    message=f"Your OTP is: {otp}\nValid for 5 minutes.",
                    from_email=None,
                    recipient_list=[email],
                )

                request.session["reset_user"] = user.id
                messages.success(request, "OTP sent to your email.")
                return redirect("verify_otp")

            except User.DoesNotExist:
                messages.error(request, "Email not registered.")

    else:
        form = EmailForm()

    return render(request, "parking/password_reset.html", {"form": form})


# =====================================================
# PASSWORD RESET STEP 2 — VERIFY OTP
# =====================================================
def verify_otp(request):
    if request.method == "POST":
        form = OTPForm(request.POST)
        if form.is_valid():
            otp_input = form.cleaned_data["otp"]
            user_id = request.session.get("reset_user")

            try:
                otp_record = PasswordResetOTP.objects.filter(
                    user_id=user_id,
                    otp=otp_input
                ).latest("created_at")

                if otp_record.is_expired():
                    messages.error(request, "OTP expired. Please resend.")
                else:
                    return redirect("set_new_password")

            except PasswordResetOTP.DoesNotExist:
                messages.error(request, "Invalid OTP.")

    else:
        form = OTPForm()

    return render(request, "parking/verify_otp.html", {"form": form})


# =====================================================
# RESEND OTP (NEW)
# =====================================================
def resend_otp(request):
    user_id = request.session.get("reset_user")

    if not user_id:
        return redirect("password_reset")

    user = User.objects.get(id=user_id)

    # Delete previous OTP
    PasswordResetOTP.objects.filter(user=user).delete()

    otp = str(random.randint(100000, 999999))

    PasswordResetOTP.objects.create(user=user, otp=otp)

    send_mail(
        subject="Smart Parking Password Reset OTP (Resent)",
        message=f"Your new OTP is: {otp}\nValid for 5 minutes.",
        from_email=None,
        recipient_list=[user.email],
    )

    messages.success(request, "New OTP sent successfully.")
    return redirect("verify_otp")


# =====================================================
# PASSWORD RESET STEP 3 — SET NEW PASSWORD
# =====================================================
def set_new_password(request):
    if request.method == "POST":
        form = NewPasswordForm(request.POST)
        if form.is_valid():
            new_password = form.cleaned_data["new_password"]
            user_id = request.session.get("reset_user")

            user = User.objects.get(id=user_id)
            user.set_password(new_password)
            user.save()

            # Clean session
            request.session.flush()

            messages.success(request, "Password updated successfully.")
            return redirect("login")

    else:
        form = NewPasswordForm()

    return render(request, "parking/set_new_password.html", {"form": form})

from django.contrib.auth.decorators import login_required

@login_required
def support(request):
    return render(request, "parking/support.html")
