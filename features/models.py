from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils import timezone

class Supervisor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone_number = models.CharField(max_length=15, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.get_full_name()}"

class GeneralMember(models.Model):
    name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=15, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Project(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    supervisor = models.ForeignKey(Supervisor, on_delete=models.CASCADE, related_name='projects')
    assigned_dates = models.JSONField(default=list)  # Store list of dates for the project
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def is_assigned_today(self):
        """Check if project is assigned for today"""
        today = timezone.now().date()
        return any(str(today) == date for date in self.assigned_dates)
    
    def get_todays_assignment(self):
        """Get today's daily assignment for this project"""
        today = timezone.now().date()
        try:
            return self.daily_assignments.get(date=today)
        except DailyAssignment.DoesNotExist:
            return None

    def __str__(self):
        return self.name

class DailyAssignment(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='daily_assignments')
    date = models.DateField()
    members = models.ManyToManyField(GeneralMember, related_name='daily_assignments')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['project', 'date']
        ordering = ['-date']

    def __str__(self):
        return f"{self.project.name} - {self.date}"

class MemberAttendance(models.Model):
    ATTENDANCE_STATUS = (
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('late', 'Late'),
    )
    
    daily_assignment = models.ForeignKey(DailyAssignment, on_delete=models.CASCADE, related_name='attendances')
    member = models.ForeignKey(GeneralMember, on_delete=models.CASCADE)
    status = models.CharField(max_length=10, choices=ATTENDANCE_STATUS, default='present')
    timestamp = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)

    class Meta:
        unique_together = ['daily_assignment', 'member']
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.member.name} - {self.status} - {self.daily_assignment.date}"

class SupervisorAction(models.Model):
    ACTION_TYPES = (
        ('left_warehouse', 'Left Warehouse'),
        ('start_shift', 'Start Shift'),
        ('break_start', 'Break Start'),
        ('break_end', 'Break End'),
        ('end_shift', 'End Shift'),
        ('reached_warehouse', 'Reached Warehouse'),
    )
    
    supervisor = models.ForeignKey(Supervisor, on_delete=models.CASCADE)
    project = models.ForeignKey(Project, on_delete=models.CASCADE)
    action_type = models.CharField(max_length=20, choices=ACTION_TYPES)
    timestamp = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)
    google_calendar_event_id = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.supervisor.user.username} - {self.action_type} - {self.timestamp}"