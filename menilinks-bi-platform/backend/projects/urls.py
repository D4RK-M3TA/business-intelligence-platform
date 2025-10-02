from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'projects', views.ProjectViewSet)
router.register(r'tasks', views.TaskViewSet)
router.register(r'milestones', views.MilestoneViewSet)
router.register(r'resources', views.ResourceViewSet)

urlpatterns = [
    path('', include(router.urls)),
    
    # Project management endpoints
    path('projects/<uuid:pk>/status/', views.ProjectStatusView.as_view(), name='project-status'),
    path('projects/<uuid:pk>/timeline/', views.ProjectTimelineView.as_view(), name='project-timeline'),
    path('projects/<uuid:pk>/budget/', views.ProjectBudgetView.as_view(), name='project-budget'),
    path('projects/<uuid:pk>/risks/', views.ProjectRisksView.as_view(), name='project-risks'),
    
    # Task management endpoints
    path('tasks/<uuid:pk>/assign/', views.TaskAssignmentView.as_view(), name='task-assignment'),
    path('tasks/<uuid:pk>/progress/', views.TaskProgressView.as_view(), name='task-progress'),
    path('tasks/<uuid:pk>/dependencies/', views.TaskDependenciesView.as_view(), name='task-dependencies'),
    
    # Milestone management endpoints
    path('milestones/<uuid:pk>/complete/', views.MilestoneCompletionView.as_view(), name='milestone-completion'),
    path('milestones/<uuid:pk>/deliverables/', views.MilestoneDeliverablesView.as_view(), name='milestone-deliverables'),
    
    # Resource management endpoints
    path('resources/<uuid:pk>/allocation/', views.ResourceAllocationView.as_view(), name='resource-allocation'),
    path('resources/<uuid:pk>/availability/', views.ResourceAvailabilityView.as_view(), name='resource-availability'),
    path('resources/<uuid:pk>/skills/', views.ResourceSkillsView.as_view(), name='resource-skills'),
    
    # Project analytics endpoints
    path('analytics/overview/', views.ProjectOverviewView.as_view(), name='project-overview'),
    path('analytics/performance/', views.ProjectPerformanceView.as_view(), name='project-performance'),
    path('analytics/burndown/', views.ProjectBurndownView.as_view(), name='project-burndown'),
    path('analytics/velocity/', views.ProjectVelocityView.as_view(), name='project-velocity'),
    
    # Project reporting endpoints
    path('reports/progress/', views.ProgressReportView.as_view(), name='progress-report'),
    path('reports/status/', views.StatusReportView.as_view(), name='status-report'),
    path('reports/executive/', views.ExecutiveReportView.as_view(), name='executive-report'),
    
    # Project planning endpoints
    path('planning/schedule/', views.ProjectScheduleView.as_view(), name='project-schedule'),
    path('planning/resources/', views.ResourcePlanningView.as_view(), name='resource-planning'),
    path('planning/costs/', views.CostPlanningView.as_view(), name='cost-planning'),
    
    # Project collaboration
    path('collaboration/team/', views.TeamCollaborationView.as_view(), name='team-collaboration'),
    path('collaboration/communication/', views.CommunicationView.as_view(), name='communication'),
    path('collaboration/documents/', views.DocumentManagementView.as_view(), name='document-management'),
] 