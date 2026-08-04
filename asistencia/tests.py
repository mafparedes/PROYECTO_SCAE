from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Curso, Estudiante, RegistroAsistencia, Sesion


class ModelosTest(TestCase):
    def setUp(self):
        self.curso = Curso.objects.create(nombre="Base de Datos")
        self.estudiante = Estudiante.objects.create(nombre="María Flores", dni="12345678")

    def test_pin_generado_con_6_digitos(self):
        sesion = Sesion.objects.create(curso=self.curso)
        self.assertEqual(len(sesion.pin), 6)
        self.assertTrue(sesion.pin.isdigit())

    def test_sesion_activa_por_defecto(self):
        sesion = Sesion.objects.create(curso=self.curso)
        self.assertTrue(sesion.esta_activa())

    def test_sesion_expira(self):
        sesion = Sesion.objects.create(curso=self.curso, duracion_minutos=1)
        sesion.fecha_expiracion = timezone.now() - timezone.timedelta(minutes=2)
        sesion.save(update_fields=["fecha_expiracion"])
        self.assertFalse(sesion.esta_activa())

    def test_sesion_cerrada_no_activa(self):
        sesion = Sesion.objects.create(curso=self.curso)
        sesion.activa = False
        sesion.save(update_fields=["activa"])
        self.assertFalse(sesion.esta_activa())

    def test_no_duplicar_asistencia(self):
        sesion = Sesion.objects.create(curso=self.curso)
        RegistroAsistencia.objects.create(estudiante=self.estudiante, sesion=sesion)
        with self.assertRaises(Exception):
            RegistroAsistencia.objects.create(estudiante=self.estudiante, sesion=sesion)


class APIViewsTest(TestCase):
    def setUp(self):
        self.curso = Curso.objects.create(nombre="Redes")
        self.estudiante = Estudiante.objects.create(nombre="Carlos Quispe", dni="87654321")

    def test_validar_pin_incorrecto(self):
        res = self.client.post(reverse("asistencia:api_validar_pin"), {"pin": "111111"})
        self.assertEqual(res.json()["existe"], False)

    def test_validar_pin_correcto(self):
        sesion = Sesion.objects.create(curso=self.curso)
        res = self.client.post(
            reverse("asistencia:api_validar_pin"), {"pin": sesion.pin}
        )
        data = res.json()
        self.assertTrue(data["existe"])
        self.assertTrue(data["activa"])

    def test_registrar_asistencia_flujo_completo(self):
        sesion = Sesion.objects.create(curso=self.curso)
        res = self.client.post(
            reverse("asistencia:api_registrar"),
            {"pin": sesion.pin, "dni": self.estudiante.dni},
        )
        self.assertTrue(res.json()["ok"])
        self.assertEqual(sesion.asistencias.count(), 1)

    def test_registrar_asistencia_duplicada(self):
        sesion = Sesion.objects.create(curso=self.curso)
        self.client.post(
            reverse("asistencia:api_registrar"),
            {"pin": sesion.pin, "dni": self.estudiante.dni},
        )
        res = self.client.post(
            reverse("asistencia:api_registrar"),
            {"pin": sesion.pin, "dni": self.estudiante.dni},
        )
        self.assertFalse(res.json()["ok"])
        self.assertEqual(res.status_code, 409)

    def test_registrar_asistencia_sesion_cerrada(self):
        sesion = Sesion.objects.create(curso=self.curso, activa=False)
        res = self.client.post(
            reverse("asistencia:api_registrar"),
            {"pin": sesion.pin, "dni": self.estudiante.dni},
        )
        self.assertFalse(res.json()["ok"])
        self.assertEqual(res.status_code, 400)

    def test_auto_registro_de_estudiante_nuevo(self):
        sesion = Sesion.objects.create(curso=self.curso)
        res = self.client.post(
            reverse("asistencia:api_registrar"),
            {"pin": sesion.pin, "dni": "99999999", "nombre": "Nueva Estudiante"},
        )
        self.assertTrue(res.json()["ok"])
        self.assertTrue(Estudiante.objects.filter(dni="99999999").exists())
