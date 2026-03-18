from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
from datetime import timedelta


# ===================================
# Parking Slot Model
# ===================================
class ParkingStatus(models.Model):
    floor = models.CharField(max_length=10)
    slot = models.CharField(max_length=10, unique=True)
    status = models.CharField(max_length=20)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.slot} - {self.status}"


# ===================================
# User Profile Model
# ===================================
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    profile_pic = models.ImageField(
        upload_to='profile_pics/',
        default='profile_pics/default.png'
    )
    contact_address = models.TextField(blank=True)

    def __str__(self):
        return self.user.username


# ===================================
# OTP Model (NEW)
# ===================================
class PasswordResetOTP(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    otp = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_expired(self):
        return timezone.now() > self.created_at + timedelta(minutes=5)

    def __str__(self):
        return f"{self.user.username} - {self.otp}"


# ===================================
# Auto Create Profile When User Created
# ===================================
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()
