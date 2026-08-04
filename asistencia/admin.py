from django.contrib import admin

from .models import Curso, Estudiante, RegistroAsistencia, Sesion


@admin.register(Estudiante)
class EstudianteAdmin(admin.ModelAdmin):
    list_display = ("nombre", "dni")
    search_fields = ("nombre", "dni")
    ordering = ("nombre",)


@admin.register(Curso)
class CursoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "cantidad_sesiones")
    search_fields = ("nombre",)

    def cantidad_sesiones(self, obj):
        return obj.sesiones.count()

    cantidad_sesiones.short_description = "Sesiones"


@admin.register(Sesion)
class SesionAdmin(admin.ModelAdmin):
    list_display = ("pin", "curso", "fecha", "activa", "fecha_expiracion", "estado")
    list_filter = ("activa", "curso")
    search_fields = ("pin", "curso__nombre")
    readonly_fields = ("fecha", "pin")

    @admin.display(description="Estado")
    def estado(self, obj):
        return "ACTIVA" if obj.esta_activa() else "EXPIRADA / CERRADA"


@admin.register(RegistroAsistencia)
class RegistroAsistenciaAdmin(admin.ModelAdmin):
    list_display = ("estudiante", "sesion", "hora_registro")
    list_filter = ("sesion__curso", "sesion")
    search_fields = ("estudiante__nombre", "estudiante__dni", "sesion__pin")
