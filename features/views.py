from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db import transaction
from datetime import datetime, timedelta
import json
from .models import Project, SupervisorAction, Supervisor, GeneralMember, DailyAssignment
from .forms import SupervisorActionForm, GeneralMemberForm, ProjectForm, DailyAssignmentForm

def is_supervisor(user):
    """Check if user is a supervisor"""
    return hasattr(user, 'supervisor')


def get_assigned_dates(project):
    """Helper function to get assigned dates from JSON field"""
    assigned_dates = project.assigned_dates
    if isinstance(assigned_dates, str):
        try:
            # Try to parse as JSON
            assigned_dates = json.loads(assigned_dates)
        except json.JSONDecodeError:
            # If it's a string with commas, split it
            if ',' in assigned_dates:
                assigned_dates = [date.strip() for date in assigned_dates.split(',')]
            else:
                # Single date string
                assigned_dates = [assigned_dates] if assigned_dates else []
    
    # Ensure we have a list
    if not isinstance(assigned_dates, list):
        assigned_dates = [assigned_dates] if assigned_dates else []
    
    return assigned_dates

@login_required
def home(request):
    """Home page - redirects supervisors to dashboard"""
    if request.user.is_authenticated:
        if is_supervisor(request.user):
            return redirect('supervisor_dashboard')
        else:
            return render(request, 'home.html', {
                'message': 'Welcome! Only supervisors can access the dashboard.'
            })
    return render(request, 'home.html')


@login_required
def add_member(request):
    """Add a new general member"""
    if not is_supervisor(request.user):
        messages.error(request, "Access denied. Supervisor login required.")
        return redirect('home')
    
    if request.method == 'POST':
        form = GeneralMemberForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Member added successfully!")
            return redirect('supervisor_dashboard')
    else:
        form = GeneralMemberForm()
    
    context = {
        'form': form,
    }
    return render(request, 'add_member.html', context)

@login_required
def add_project(request):
    """Add a new project and assign self as supervisor"""
    if not is_supervisor(request.user):
        messages.error(request, "Access denied. Supervisor login required.")
        return redirect('home')
    
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.supervisor = request.user.supervisor
            
            # Get selected dates from the request
            selected_dates = request.POST.getlist('selected_dates')
            if not selected_dates:
                messages.error(request, "Please select at least one date.")
                return render(request, 'add_project.html', {'form': form})
            
            project.assigned_dates = sorted(selected_dates)
            project.save()
            
            messages.success(request, "Project created successfully!")
            return redirect('project_detail', project_id=project.id)
    else:
        form = ProjectForm()
    
    context = {
        'form': form,
    }
    return render(request, 'add_project.html', context)


@login_required
def record_action(request, project_id):
    """Record supervisor actions for a specific project"""
    if not is_supervisor(request.user):
        messages.error(request, "Access denied. Supervisor login required.")
        return redirect('home')
    
    project = get_object_or_404(Project, id=project_id, supervisor=request.user.supervisor)
    supervisor = request.user.supervisor
    today = timezone.now().date()
    today_str = str(today)
    
    # Check if project is assigned for today (SQLite compatible)
    assigned_dates = get_assigned_dates(project)
    
    if today_str not in assigned_dates:
        messages.error(request, f"This project is not assigned for today ({today}).")
        return redirect('project_detail', project_id=project.id)
    
    if request.method == 'POST':
        form = SupervisorActionForm(request.POST)
        if form.is_valid():
            action = form.save(commit=False)
            action.supervisor = supervisor
            action.project = project
            action.save()
            
            messages.success(request, f"Action '{action.get_action_type_display()}' recorded successfully!")
            return redirect('project_detail', project_id=project.id)
        else:
            # Debug: Print form errors
            print("Form errors:", form.errors)
            messages.error(request, "Please correct the errors below.")
    else:
        form = SupervisorActionForm()
    
    context = {
        'project': project,
        'form': form,
        'today': today,
    }
    return render(request, 'record_action.html', context)

@login_required
def supervisor_dashboard(request):
    """Main dashboard for supervisors - removed action recording"""
    if not is_supervisor(request.user):
        messages.error(request, "Access denied. Supervisor login required.")
        return redirect('home')
    
    supervisor = request.user.supervisor
    projects = Project.objects.filter(supervisor=supervisor, is_active=True)
    members = GeneralMember.objects.all()
    
    # Get today's date and today's projects
    today = timezone.now().date()
    today_str = str(today)
    
    # Filter projects assigned for today (SQLite compatible)
    todays_projects = []
    for project in projects:
        assigned_dates = get_assigned_dates(project)
        if today_str in assigned_dates:
            todays_projects.append(project)
    
    context = {
        'projects': projects,
        'members': members,
        'projects_count': projects.count(),
        'members_count': members.count(),
        'todays_projects': todays_projects,
        'today': today,
    }
    return render(request, 'supervisor_dashboard.html', context)

@login_required
def add_project(request):
    """Add a new project and assign self as supervisor"""
    if not is_supervisor(request.user):
        messages.error(request, "Access denied. Supervisor login required.")
        return redirect('home')
    
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.supervisor = request.user.supervisor
            
            # Get selected dates from the request
            selected_dates = request.POST.get('selected_dates', '')
            if not selected_dates:
                messages.error(request, "Please select at least one date.")
                return render(request, 'add_project.html', {'form': form})
            
            # Split the comma-separated dates and store as proper JSON
            dates_list = [date.strip() for date in selected_dates.split(',') if date.strip()]
            project.assigned_dates = dates_list
            project.save()
            
            messages.success(request, "Project created successfully!")
            return redirect('project_detail', project_id=project.id)
    else:
        form = ProjectForm()
    
    context = {
        'form': form,
    }
    return render(request, 'add_project.html', context)

@login_required
@login_required
def project_detail(request, project_id):
    """Project detail page with summary and actions"""
    if not is_supervisor(request.user):
        messages.error(request, "Access denied. Supervisor login required.")
        return redirect('home')
    
    project = get_object_or_404(Project, id=project_id, supervisor=request.user.supervisor)
    
    # Get today's date
    today = timezone.now().date()
    today_str = str(today)
    
    # Get assignments for this project
    assignments = DailyAssignment.objects.filter(project=project).order_by('-date')
    
    # Get all actions for this project (not just recent)
    all_actions = SupervisorAction.objects.filter(project=project).order_by('timestamp')
    
    # Check if project is assigned today (SQLite compatible)
    assigned_dates = get_assigned_dates(project)
    is_assigned_today = today_str in assigned_dates
    
    # Debug print (remove in production)
    print(f"Today: {today_str}")
    print(f"Project dates: {assigned_dates}")
    print(f"Is assigned today: {is_assigned_today}")
    
    # Calculate summary statistics
    total_actions = all_actions.count()
    actions_with_notes = all_actions.exclude(notes='').count()
    
    # Calculate total hours worked (simplified)
    total_hours = total_actions * 0.5  # Approximate 30 minutes per action
    
    # Get unique members who worked on this project
    unique_members = set()
    for assignment in assignments:
        for member in assignment.members.all():
            unique_members.add(member.name)
    
    # Group actions by date for the timeline
    actions_by_date = {}
    for action in all_actions:
        date_key = action.timestamp.strftime('%Y-%m-%d')
        if date_key not in actions_by_date:
            actions_by_date[date_key] = []
        actions_by_date[date_key].append(action)
    
    context = {
        'project': project,
        'assignments': assignments,
        'recent_actions': all_actions[:10],
        'all_actions': all_actions,
        'today': today,
        'is_assigned_today': is_assigned_today,
        'assigned_dates_list': assigned_dates,
        'summary_stats': {
            'total_actions': total_actions,
            'actions_with_notes': actions_with_notes,
            'total_hours': round(total_hours, 2),
            'unique_members_count': len(unique_members),
            'unique_members': sorted(unique_members),
            'assignment_dates_count': assignments.count(),
        },
        'actions_by_date': actions_by_date,
    }
    return render(request, 'project_detail.html', context)



@login_required
def assign_members(request, project_id):
    """Assign members to specific dates for a project"""
    if not is_supervisor(request.user):
        messages.error(request, "Access denied. Supervisor login required.")
        return redirect('home')
    
    project = get_object_or_404(Project, id=project_id, supervisor=request.user.supervisor)
    
    # Get the properly parsed assigned dates
    assigned_dates = get_assigned_dates(project)
    
    if request.method == 'POST':
        # Get selected date from the request
        selected_date = request.POST.get('selected_date')
        if not selected_date:
            messages.error(request, "Please select a date.")
            return redirect('assign_members', project_id=project.id)
        
        form = DailyAssignmentForm(request.POST)
        if form.is_valid():
            members = form.cleaned_data['members']
            
            # Convert string to date object
            date_obj = datetime.strptime(selected_date, '%Y-%m-%d').date()
            
            # Create or update assignment
            assignment, created = DailyAssignment.objects.get_or_create(
                project=project,
                date=date_obj
            )
            assignment.members.set(members)
            
            action = "created" if created else "updated"
            messages.success(request, f"Members assignment {action} for {selected_date}!")
            return redirect('project_detail', project_id=project.id)
    else:
        form = DailyAssignmentForm()
    
    context = {
        'project': project,
        'form': form,
        'assigned_dates': assigned_dates,  # Use the parsed list
    }
    return render(request, 'assign_members.html', context)