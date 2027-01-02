"""URL routes for Dynamic Database-Driven T'Put Reporting System."""

from django.urls import path

from reports.views import (
    audit_history_view,
    cell_mode_switch_api,
    cell_registry_search_api,
    cell_source_preview_api,
    cell_source_save_api,
    cell_tag_mapping_api,
    column_add_view,
    column_delete_view,
    column_update_view,
    compatible_units_api,
    home_view,
    row_add_view,
    row_delete_view,
    tag_management_view,
    tag_master_search_api,
    tput_formula_preview_api,
    tput_formula_save_api,
    tput_save_view,
    tput_sync_state_api,
    tput_view,
    unit_management_view,
)

app_name = "reports"

urlpatterns = [
    path("", home_view, name="home"),
    path("tput/", tput_view, name="tput"),
    path("tput/save/", tput_save_view, name="tput_save"),
    path("tput/sync-state/", tput_sync_state_api, name="tput_sync_state"),
    path("tput/row/add/", row_add_view, name="row_add"),
    path("tput/row/delete/", row_delete_view, name="row_delete"),
    path("tput/column/add/", column_add_view, name="column_add"),
    path("tput/column/update/", column_update_view, name="column_update"),
    path("tput/column/delete/", column_delete_view, name="column_delete"),
    path("tput/cell/mode/", cell_mode_switch_api, name="cell_mode_switch"),
    path("tput/cell/tags/", cell_tag_mapping_api, name="cell_tag_mapping"),
    path("tput/cell/source/preview/", cell_source_preview_api, name="cell_source_preview"),
    path("tput/cell/source/save/", cell_source_save_api, name="cell_source_save"),
    path("tput/tags/search/", tag_master_search_api, name="tag_master_search"),
    path("tput/formula/preview/", tput_formula_preview_api, name="tput_formula_preview"),
    path("tput/formula/save/", tput_formula_save_api, name="tput_formula_save"),
    path("tput/cells/search/", cell_registry_search_api, name="cell_registry_search"),
    path("tput/units/", unit_management_view, name="unit_management"),
    path("tput/units/compatible/", compatible_units_api, name="compatible_units"),
    path("tput/tags/", tag_management_view, name="tag_management"),
    path("tput/audit/", audit_history_view, name="audit_history"),
]
