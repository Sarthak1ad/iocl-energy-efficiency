"""URL routes for Daily E&L Reporting and Admin Review."""

from django.urls import path

from reports.views import (
    admin_dashboard_view,
    admin_review_submission_view,
    daily_report_view,
)

app_name = "reports"

urlpatterns = [
    path("", daily_report_view, name="daily_report"),
    path("reports/admin/", admin_dashboard_view, name="admin_dashboard"),
    path("reports/admin/review/<int:submission_id>/", admin_review_submission_view, name="admin_review"),
]
