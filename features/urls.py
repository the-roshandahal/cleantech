from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('supervisor/dashboard/', views.supervisor_dashboard, name='supervisor_dashboard'),
    path('supervisor/add-member/', views.add_member, name='add_member'),
    path('supervisor/add-project/', views.add_project, name='add_project'),
    path('supervisor/project/<int:project_id>/', views.project_detail, name='project_detail'),
    path('supervisor/project/<int:project_id>/assign-members/', views.assign_members, name='assign_members'),
    path('supervisor/project/<int:project_id>/record-action/', views.record_action, name='record_action'),
]