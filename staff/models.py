from django.db import models
from accounts.models import User


class LeaveRequest(models.Model):
    STATUS = [('pending', 'Pending'), ('approved', 'Approved'), ('rejected', 'Rejected')]
    staff      = models.ForeignKey(User, on_delete=models.CASCADE, related_name='leave_requests')
    reason     = models.TextField()
    status     = models.CharField(max_length=20, choices=STATUS, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.staff.username} — {self.status}'


class Promotion(models.Model):
    title      = models.CharField(max_length=255)
    image      = models.ImageField(upload_to='promotions/')
    is_active  = models.BooleanField(default=True)
    added_by   = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='promotions')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Message(models.Model):
    SENDER_ROLE = [('user', 'User'), ('staff', 'Staff')]
    user        = models.ForeignKey(User, on_delete=models.CASCADE, related_name='messages_received')
    staff       = models.ForeignKey(User, on_delete=models.CASCADE, related_name='messages_handled')
    sender_role = models.CharField(max_length=10, choices=SENDER_ROLE)
    content     = models.TextField()
    is_read     = models.BooleanField(default=False)
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.sender_role} — {self.created_at}'

        # 
class Complaint(models.Model):
    STATUS_CHOICES = [('pending', 'Pending'), ('replied', 'Replied')]
    user       = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='complaints')
    message    = models.TextField()
    reply      = models.TextField(blank=True, null=True)
    replied_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='complaint_replies')
    status     = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Complaint #{self.pk} by {self.user.username}'