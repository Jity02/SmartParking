from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Count
from django.views.decorators.http import require_POST
from parking.models import ParkingStatus
from .models import SlotControl, AdminActionLog
from .forms import AdminUserAddForm, AdminUserEditForm


# 🔐 Only Staff (Admin) Access
def admin_required(user):
    return user.is_staff


@login_required
@user_passes_test(admin_required)
def admin_dashboard(request):

    slots = ParkingStatus.objects.select_related("control").all().order_by("floor", "slot")

    total = slots.count()
    occupied = slots.filter(status="occupied").count()
    available = total - occupied

    # Ensure every slot has control object
    for slot in slots:
        SlotControl.objects.get_or_create(slot=slot)

    # Refresh to get controls
    slots = ParkingStatus.objects.select_related("control").all().order_by("floor", "slot")

    # Recent activity log
    recent_actions = AdminActionLog.objects.select_related("slot", "admin").order_by("-timestamp")[:15]

    # Group slots by floor
    from collections import defaultdict
    floors_map = defaultdict(list)
    for s in slots:
        floors_map[s.floor].append(s)

    return render(request, "controlpanel/admin_dashboard.html", {
        "active_nav": "allotment",
        "slots": slots,
        "floors_map": dict(floors_map),
        "total": total,
        "available": available,
        "occupied": occupied,
        "recent_actions": recent_actions,
    })


# ===============================
# ADMIN USERS
# ===============================
@login_required
@user_passes_test(admin_required)
def admin_users(request):
    users = User.objects.all().order_by("-date_joined")
    staff_count = User.objects.filter(is_staff=True).count()
    return render(request, "controlpanel/admin_users.html", {
        "active_nav": "users",
        "users": users,
        "staff_count": staff_count,
    })


@login_required
@user_passes_test(admin_required)
def admin_add_user(request):
    if request.method == "POST":
        form = AdminUserAddForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, f"User '{form.cleaned_data['username']}' added successfully.")
            return redirect("admin_users")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = AdminUserAddForm()

    return render(request, "controlpanel/admin_user_form.html", {
        "active_nav": "users",
        "form": form,
        "form_title": "Add New User",
        "form_action": "Add User",
    })


@login_required
@user_passes_test(admin_required)
def admin_edit_user(request, user_id):
    user = get_object_or_404(User, id=user_id)

    if request.method == "POST":
        form = AdminUserEditForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, f"User '{user.username}' updated successfully.")
            return redirect("admin_users")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = AdminUserEditForm(instance=user)

    return render(request, "controlpanel/admin_user_form.html", {
        "active_nav": "users",
        "form": form,
        "form_title": f"Edit User: {user.username}",
        "form_action": "Save Changes",
        "edit_mode": True,
    })


@login_required
@user_passes_test(admin_required)
@require_POST
def admin_delete_user(request, user_id):
    user = get_object_or_404(User, id=user_id)

    # Prevent self-deletion
    if user.id == request.user.id:
        messages.error(request, "You cannot delete your own account.")
        return redirect("admin_users")

    # Prevent deleting last admin
    staff_count = User.objects.filter(is_staff=True).count()
    if user.is_staff and staff_count <= 1:
        messages.error(request, "Cannot delete the last administrator.")
        return redirect("admin_users")

    username = user.username
    user.delete()
    messages.success(request, f"User '{username}' has been removed.")
    return redirect("admin_users")


# ===============================
# ADMIN REPORTS
# ===============================
@login_required
@user_passes_test(admin_required)
def admin_reports(request):
    slots = ParkingStatus.objects.all()
    total = slots.count()
    occupied = slots.filter(status="occupied").count()
    available = total - occupied

    # Activity stats
    actions_by_type = AdminActionLog.objects.values("action_type").annotate(
        count=Count("id")
    ).order_by("-count")

    # Recent actions (full log)
    recent_actions = AdminActionLog.objects.select_related("slot", "admin").order_by("-timestamp")[:50]

    # By floor
    from collections import defaultdict
    floor_stats = defaultdict(lambda: {"total": 0, "occupied": 0, "available": 0})
    for s in slots:
        floor_stats[s.floor]["total"] += 1
        if s.status == "occupied":
            floor_stats[s.floor]["occupied"] += 1
        else:
            floor_stats[s.floor]["available"] += 1

    return render(request, "controlpanel/admin_reports.html", {
        "active_nav": "reports",
        "total": total,
        "available": available,
        "occupied": occupied,
        "actions_by_type": actions_by_type,
        "recent_actions": recent_actions,
        "floor_stats": dict(floor_stats),
    })


# ===============================
# ADMIN SETTINGS
# ===============================
@login_required
@user_passes_test(admin_required)
def admin_settings(request):
    return render(request, "controlpanel/admin_settings.html", {
        "active_nav": "settings",
    })


# ===============================
# ADMIN CONTROLS
# ===============================

@login_required
@user_passes_test(admin_required)
def toggle_status(request, slot_id):
    slot = get_object_or_404(ParkingStatus, id=slot_id)

    if slot.status == "occupied":
        slot.status = "empty"
    else:
        slot.status = "occupied"

    slot.save()

    AdminActionLog.objects.create(
        admin=request.user, slot=slot, action_type="status_toggle"
    )

    return JsonResponse({"status": slot.status})


@login_required
@user_passes_test(admin_required)
def toggle_lock(request, slot_id):
    slot = get_object_or_404(ParkingStatus, id=slot_id)
    control, _ = SlotControl.objects.get_or_create(slot=slot)

    control.is_locked = not control.is_locked
    control.save()

    AdminActionLog.objects.create(
        admin=request.user, slot=slot, action_type="lock_toggle"
    )

    return JsonResponse({"locked": control.is_locked})


@login_required
@user_passes_test(admin_required)
def toggle_maintenance(request, slot_id):
    slot = get_object_or_404(ParkingStatus, id=slot_id)
    control, _ = SlotControl.objects.get_or_create(slot=slot)

    control.maintenance_mode = not control.maintenance_mode

    # If entering maintenance, force slot to empty
    if control.maintenance_mode:
        slot.status = "empty"
        slot.save()

    control.save()

    AdminActionLog.objects.create(
        admin=request.user, slot=slot, action_type="maintenance_toggle"
    )

    return JsonResponse({
        "maintenance": control.maintenance_mode
    })


@login_required
@user_passes_test(admin_required)
def toggle_override(request, slot_id):
    slot = get_object_or_404(ParkingStatus, id=slot_id)
    control, _ = SlotControl.objects.get_or_create(slot=slot)

    control.is_manual_override = not control.is_manual_override
    control.save()

    AdminActionLog.objects.create(
        admin=request.user, slot=slot, action_type="override_toggle"
    )

    return JsonResponse({"override": control.is_manual_override})