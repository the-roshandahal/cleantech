from django.contrib import admin
from django.contrib.auth.models import User
from .models import Supervisor, GeneralMember, Project, DailyAssignment, MemberAttendance, SupervisorAction

# Supervisor inline for User admin
class SupervisorInline(admin.StackedInline):
    model = Supervisor
    can_delete = False

# Custom User Admin
class CustomUserAdmin(admin.ModelAdmin):
    inlines = [SupervisorInline]
    list_display = ['username', 'email', 'first_name', 'last_name', 'is_staff']

# Register all models
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)
admin.site.register(Supervisor)
admin.site.register(GeneralMember)
admin.site.register(Project)
admin.site.register(DailyAssignment)
admin.site.register(MemberAttendance)
admin.site.register(SupervisorAction)