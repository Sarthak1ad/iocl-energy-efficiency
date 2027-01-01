"""URL routes for IOCL Portal (Foundation + T'Put Data & Formula Engine)."""

from django.urls import path

from reports.views import (
    cell_registry_search_api,
    home_view,
    tput_formula_preview_api,
    tput_formula_save_api,
    tput_save_view,
    tput_view,
)

app_name = "reports"

urlpatterns = [
    path("", home_view, name="home"),
    path("tput/", tput_view, name="tput"),
    path("tput/save/", tput_save_view, name="tput_save"),
    path("tput/formula/preview/", tput_formula_preview_api, name="tput_formula_preview"),
    path("tput/formula/save/", tput_formula_save_api, name="tput_formula_save"),
    path("tput/cells/search/", cell_registry_search_api, name="cell_registry_search"),
]
