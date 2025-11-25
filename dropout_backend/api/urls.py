from django.urls import path
from .views.upload_views import upload_files, full_dataset, dataset_history
from .views.risk_views import risk_results, risk_results_by_set
from .views.dashboard_views import dashboard_stats
from .views.auth_views import register

urlpatterns = [
    path('upload/', upload_files, name='upload_files'),
    path("full-dataset/", full_dataset),   # GET /api/full-dataset/?set_id=3
    path("results/", risk_results),
    path("results/by-set/", risk_results_by_set),
    path("history/", dataset_history),  # ⭐ NEW
    # Dashboard API
    path("dashboard/", dashboard_stats),
    # Auth
    path("auth/register/", register),
]