from django.urls import path

from . import views

app_name = "asistencia"

urlpatterns = [
    path("", views.home, name="home"),
    path("registrar/", views.portal_estudiante, name="registrar"),
    path("api/validar-pin/", views.api_validar_pin, name="api_validar_pin"),
    path("api/validar-dni/", views.api_validar_dni, name="api_validar_dni"),
    path("api/registrar-asistencia/", views.api_registrar_asistencia, name="api_registrar"),
    path("docente/", views.panel_docente, name="docente"),
    path("docente/sesion/<int:pk>/", views.sesion_detalle, name="sesion_detalle"),
    path(
        "docente/sesion/<int:id>/eliminar/",
        views.eliminar_sesion,
        name="eliminar_sesion",
    ),
    path(
        "asistencia/<int:id>/eliminar/",
        views.eliminar_asistencia,
        name="eliminar_asistencia",
    ),
    path("docente/limpiar-sistema/", views.limpiar_sistema, name="limpiar_sistema"),
    path(
        "docente/reporte/sesion/<int:pk>/",
        views.reporte_sesion_csv,
        name="reporte_sesion",
    ),
    path("docente/reporte/global/", views.reporte_global_csv, name="reporte_global"),
]
