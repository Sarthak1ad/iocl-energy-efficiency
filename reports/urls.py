"""URL routes for User & Admin reporting, shared Tier 1-4 views, and Admin config/history."""

from django.urls import path

from reports.views import (
    admin_config_view,
    admin_history_view,
    home_dashboard_view,
    tier_view,
    tput_save_values_view,
    tput_sheet_view,
)

app_name = "reports"

urlpatterns = [
    path("", home_dashboard_view, name="home"),
    path("tput/", tput_sheet_view, name="tput_sheet"),
    path("tput/save-values/", tput_save_values_view, name="tput_save_values"),
    path("tier/<int:tier_num>/", tier_view, name="tier"),
    path("admin-panel/config/", admin_config_view, name="admin_config"),
    path("admin-panel/history/", admin_history_view, name="admin_history"),
]
