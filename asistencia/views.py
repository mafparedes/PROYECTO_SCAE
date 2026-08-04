import csv
from datetime import timedelta

from django.contrib import messages
from django.contrib.sessions.models import Session
from django.core.cache import cache
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .models import Curso, Estudiante, RegistroAsistencia, Sesion


def home(request):
    tarjetas = [
        {
            "icono": "&#128273;",
            "titulo": "PIN por sesión",
            "descripcion": "Cada clase genera un código único de 6 dígitos que caduca automáticamente.",
        },
        {
            "icono": "&#10003;",
            "titulo": "Sin duplicados",
            "descripcion": "Un estudiante solo puede registrar su presencia una única vez por sesión.",
        },
        {
            "icono": "&#9200;",
            "titulo": "Hora automática",
            "descripcion": "El sistema guarda la fecha, hora y minuto exacto de cada asistencia.",
        },
        {
            "icono": "&#128200;",
            "titulo": "Reportes CSV",
            "descripcion": "Exporta planillas de asistencia listas para tu registro académico.",
        },
    ]
    return render(request, "asistencia/home.html", {"tarjetas": tarjetas})


# ---------------------------------------------------------------------------
# PORTAL PÚBLICO DEL ESTUDIANTE
# ---------------------------------------------------------------------------

def portal_estudiante(request):
    """Formulario con soporte sin JavaScript (fallback con POST clásico)."""
    if request.method == "POST":
        return _registrar_asistencia_post(request)
    return render(request, "asistencia/registro.html")


def _registrar_asistencia_post(request):
    pin = request.POST.get("pin", "").strip()
    dni = request.POST.get("dni", "").strip()
    nombre = request.POST.get("nombre", "").strip()

    sesion = Sesion.objects.filter(pin=pin).select_related("curso").first()
    if not sesion:
        messages.error(request, "El PIN ingresado no existe.")
        return redirect("asistencia:registrar")
    if not sesion.esta_activa():
        messages.error(request, "La sesión asociada a este PIN ya no está activa o expiró.")
        return redirect("asistencia:registrar")

    estudiante = Estudiante.objects.filter(dni=dni).first()
    if not estudiante:
        if nombre:
            if Estudiante.objects.filter(dni=dni).exists():
                messages.error(request, "Ese DNI ya está registrado con otro nombre.")
                return redirect("asistencia:registrar")
            estudiante = Estudiante.objects.create(nombre=nombre, dni=dni)
        else:
            messages.error(
                request,
                "No se encontró ningún estudiante con ese DNI. Indica tu nombre para registrarte.",
            )
            return redirect("asistencia:registrar")

    if RegistroAsistencia.objects.filter(estudiante=estudiante, sesion=sesion).exists():
        messages.error(
            request,
            f"Ya registraste tu asistencia a {sesion.curso.nombre}. No puedes registrarte dos veces.",
        )
        return redirect("asistencia:registrar")

    RegistroAsistencia.objects.create(estudiante=estudiante, sesion=sesion)
    messages.success(
        request,
        f"¡Asistencia registrada, {estudiante.nombre}! Bienvenido/a a {sesion.curso.nombre}.",
    )
    return redirect("asistencia:registrar")


# ---------------------------------------------------------------------------
# API (validación en tiempo real para el portal del estudiante)
# ---------------------------------------------------------------------------

def api_validar_pin(request):
    if request.method != "POST":
        return JsonResponse({"error": "Método no permitido."}, status=405)
    pin = request.POST.get("pin", "").strip()
    sesion = Sesion.objects.filter(pin=pin).select_related("curso").first()
    if not sesion:
        return JsonResponse({"existe": False, "activa": False})
    if not sesion.esta_activa():
        return JsonResponse(
            {"existe": True, "activa": False, "curso": sesion.curso.nombre}
        )
    return JsonResponse(
        {
            "existe": True,
            "activa": True,
            "curso": sesion.curso.nombre,
            "sesion_id": sesion.id,
        }
    )


def api_validar_dni(request):
    if request.method != "POST":
        return JsonResponse({"error": "Método no permitido."}, status=405)
    dni = request.POST.get("dni", "").strip()
    if not dni or len(dni) != 8 or not dni.isdigit():
        return JsonResponse({"existe": False, "valido": False})
    estudiante = Estudiante.objects.filter(dni=dni).first()
    if not estudiante:
        return JsonResponse({"existe": False, "valido": True})
    return JsonResponse({"existe": True, "valido": True, "nombre": estudiante.nombre})


def api_registrar_asistencia(request):
    if request.method != "POST":
        return JsonResponse({"error": "Método no permitido."}, status=405)
    pin = request.POST.get("pin", "").strip()
    dni = request.POST.get("dni", "").strip()
    nombre = request.POST.get("nombre", "").strip()

    sesion = Sesion.objects.filter(pin=pin).select_related("curso").first()
    if not sesion:
        return JsonResponse({"ok": False, "mensaje": "El PIN ingresado no existe."}, status=404)
    if not sesion.esta_activa():
        return JsonResponse(
            {"ok": False, "mensaje": "La sesión ya no está activa o el PIN expiró."},
            status=400,
        )

    estudiante = Estudiante.objects.filter(dni=dni).first()
    if not estudiante:
        if not nombre or len(nombre) < 3:
            return JsonResponse(
                {"ok": False, "mensaje": "Indica tu nombre completo para completar tu registro."},
                status=400,
            )
        estudiante = Estudiante.objects.create(nombre=nombre.strip(), dni=dni)

    if RegistroAsistencia.objects.filter(estudiante=estudiante, sesion=sesion).exists():
        return JsonResponse(
            {"ok": False, "mensaje": f"Ya registraste tu asistencia a {sesion.curso.nombre}."},
            status=409,
        )

    registro = RegistroAsistencia.objects.create(estudiante=estudiante, sesion=sesion)
    return JsonResponse(
        {
            "ok": True,
            "nombre": estudiante.nombre,
            "curso": sesion.curso.nombre,
            "hora": timezone.localtime(registro.hora_registro).strftime("%H:%M:%S"),
        }
    )


# ---------------------------------------------------------------------------
# EXPERIENCIA DEL DOCENTE
# ---------------------------------------------------------------------------

def panel_docente(request):
    cursos = Curso.objects.all()
    sesiones = Sesion.objects.select_related("curso").prefetch_related("asistencias")[:40]

    if request.method == "POST":
        curso_id = request.POST.get("curso")
        duracion = request.POST.get("duracion_minutos", "60")

        if not curso_id:
            messages.error(request, "Selecciona un curso para iniciar la sesión.")
            return redirect("asistencia:docente")

        curso = get_object_or_404(Curso, pk=curso_id)
        sesion = Sesion.objects.create(
            curso=curso,
            activa=True,
            duracion_minutos=max(1, min(int(duracion or 60), 720)),
        )
        messages.success(
            request,
            f"Sesión iniciada para {curso.nombre}. Comparte el PIN con tus estudiantes.",
        )
        return redirect("asistencia:sesion_detalle", pk=sesion.pk)

    context = {
        "cursos": cursos,
        "sesiones": sesiones,
        "sesiones_activas": [s for s in sesiones if s.esta_activa()],
        "total_asistencias": RegistroAsistencia.objects.count(),
    }
    return render(request, "asistencia/panel_docente.html", context)


def sesion_detalle(request, pk):
    sesion = get_object_or_404(
        Sesion.objects.select_related("curso").prefetch_related(
            "asistencias__estudiante"
        ),
        pk=pk,
    )
    registros = sesion.asistencias.select_related("estudiante").order_by("hora_registro")

    if request.method == "POST":
        accion = request.POST.get("accion", "")
        if accion == "cerrar":
            sesion.activa = False
            sesion.save(update_fields=["activa"])
            messages.success(request, "Sesión cerrada. El PIN ya no es válido.")
        elif accion == "abrir":
            sesion.activa = True
            sesion.save(update_fields=["activa"])
            messages.success(request, "Sesión reactivada. El PIN vuelve a ser válido.")
        return redirect("asistencia:sesion_detalle", pk=sesion.pk)

    context = {
        "sesion": sesion,
        "registros": registros,
        "activa": sesion.esta_activa(),
        "segundos_restantes": sesion.fecha_expiracion and int(
            (sesion.fecha_expiracion - timezone.now()).total_seconds()
        ),
    }
    return render(request, "asistencia/sesion_detalle.html", context)


# ---------------------------------------------------------------------------
# GESTIÓN DE DATOS (CRUD)
# ---------------------------------------------------------------------------

@require_POST
def eliminar_sesion(request, id):
    """Elimina una sesión y, por cascada (on_delete=CASCADE), todas sus asistencias."""
    sesion = get_object_or_404(Sesion, pk=id)
    total_asistencias = sesion.asistencias.count()
    curso_nombre = sesion.curso.nombre
    sesion.delete()
    messages.success(
        request,
        f"Sesión de {curso_nombre} eliminada junto con sus {total_asistencias} asistencia(s) vinculada(s).",
    )
    return redirect("asistencia:docente")


@require_POST
def eliminar_asistencia(request, id):
    """Elimina un registro puntual de asistencia (por ejemplo, si hubo un error)."""
    registro = get_object_or_404(RegistroAsistencia, pk=id)
    estudiante_nombre = registro.estudiante.nombre
    sesion_pk = registro.sesion.pk
    registro.delete()
    messages.success(request, f"Asistencia de {estudiante_nombre} eliminada.")
    return redirect("asistencia:sesion_detalle", pk=sesion_pk)


@require_POST
def limpiar_sistema(request):
    """Opción nuclear del administrador: vacía asistencias, caché y sesiones de usuario."""
    total_asistencias = RegistroAsistencia.objects.count()

    RegistroAsistencia.objects.all().delete()

    cache.clear()

    session_ids = list(Session.objects.values_list("session_key", flat=True))
    Session.objects.all().delete()
    request.session.flush()

    messages.success(
        request,
        f"Limpieza total completada: {total_asistencias} asistencia(s) eliminadas, "
        f"{len(session_ids)} sesión(es) de usuario expirada(s) y caché de Django vaciado.",
    )
    return redirect("asistencia:docente")


# ---------------------------------------------------------------------------
# REPORTES
# ---------------------------------------------------------------------------

def _respuesta_csv(nombre_archivo):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="{nombre_archivo}"'
    response.write("\ufeff")
    return response


def reporte_sesion_csv(request, pk):
    sesion = get_object_or_404(Sesion, pk=pk)
    registros = sesion.asistencias.select_related("estudiante").order_by("hora_registro")

    response = _respuesta_csv(f"reporte_sesion_{sesion.pin}.csv")
    writer = csv.writer(response)
    writer.writerow(["REPORTE DE ASISTENCIA - SCAE"])
    writer.writerow(["Curso", sesion.curso.nombre])
    writer.writerow(["PIN", sesion.pin])
    writer.writerow(["Fecha", timezone.localtime(sesion.fecha).strftime("%d/%m/%Y %H:%M")])
    writer.writerow([])
    writer.writerow(["#", "Estudiante", "DNI", "Hora de registro"])
    for i, r in enumerate(registros, start=1):
        writer.writerow(
            [
                i,
                r.estudiante.nombre,
                r.estudiante.dni,
                timezone.localtime(r.hora_registro).strftime("%d/%m/%Y %H:%M:%S"),
            ]
        )
    writer.writerow([])
    writer.writerow(["Total de asistencias", registros.count()])
    return response


def reporte_global_csv(request):
    registros = (
        RegistroAsistencia.objects.select_related("estudiante", "sesion__curso")
        .order_by("-hora_registro")
    )

    response = _respuesta_csv("reporte_global_scae.csv")
    writer = csv.writer(response)
    writer.writerow(["REPORTE GLOBAL DE ASISTENCIAS - SCAE"])
    writer.writerow(["Generado", timezone.localtime(timezone.now()).strftime("%d/%m/%Y %H:%M")])
    writer.writerow([])
    writer.writerow(["Estudiante", "DNI", "Curso", "Sesión PIN", "Fecha", "Hora de registro"])
    for r in registros:
        writer.writerow(
            [
                r.estudiante.nombre,
                r.estudiante.dni,
                r.sesion.curso.nombre,
                r.sesion.pin,
                timezone.localtime(r.sesion.fecha).strftime("%d/%m/%Y"),
                timezone.localtime(r.hora_registro).strftime("%d/%m/%Y %H:%M:%S"),
            ]
        )
    writer.writerow([])
    writer.writerow(["Total de asistencias", registros.count()])
    return response
