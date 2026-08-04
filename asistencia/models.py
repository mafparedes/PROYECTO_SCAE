import random
from datetime import timedelta

from django.core.validators import MinLengthValidator, RegexValidator
from django.db import models
from django.utils import timezone

DIGITOS_DNI = RegexValidator(
    r"^\d{8}$",
    "El DNI debe contener exactamente 8 dígitos numéricos.",
)
DIGITOS_PIN = RegexValidator(
    r"^\d{6}$",
    "El PIN debe contener exactamente 6 dígitos numéricos.",
)


class Estudiante(models.Model):
    nombre = models.CharField(max_length=120, verbose_name="Nombre completo")
    dni = models.CharField(
        max_length=8,
        unique=True,
        validators=[MinLengthValidator(8), DIGITOS_DNI],
        verbose_name="DNI",
    )

    class Meta:
        verbose_name = "Estudiante"
        verbose_name_plural = "Estudiantes"
        ordering = ["nombre"]

    def __str__(self):
        return f"{self.nombre} ({self.dni})"


class Curso(models.Model):
    nombre = models.CharField(max_length=120, verbose_name="Unidad didáctica")

    class Meta:
        verbose_name = "Curso"
        verbose_name_plural = "Cursos"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Sesion(models.Model):
    curso = models.ForeignKey(
        Curso,
        on_delete=models.CASCADE,
        related_name="sesiones",
        verbose_name="Curso",
    )
    fecha = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de creación")
    pin = models.CharField(
        max_length=6,
        unique=True,
        validators=[MinLengthValidator(6), DIGITOS_PIN],
        verbose_name="PIN",
    )
    activa = models.BooleanField(default=True, verbose_name="Activa")
    duracion_minutos = models.PositiveIntegerField(
        default=60,
        verbose_name="Duración (minutos)",
        help_text="Tiempo de vida del PIN desde la creación de la sesión.",
    )
    fecha_expiracion = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Fecha de expiración",
        help_text="Si está vacío, la sesión no expira automáticamente.",
    )

    class Meta:
        verbose_name = "Sesión"
        verbose_name_plural = "Sesiones"
        ordering = ["-fecha"]

    def __str__(self):
        return f"{self.curso.nombre} - {self.fecha:%d/%m/%Y %H:%M}"

    def save(self, *args, **kwargs):
        if not self.pin:
            self.pin = self._generar_pin_unico()
        if self.fecha_expiracion is None:
            base = self.fecha or timezone.now()
            self.fecha_expiracion = base + timedelta(minutes=self.duracion_minutos)
        super().save(*args, **kwargs)

    def esta_activa(self):
        """Una sesión está abierta si su flag lo indica y no ha expirado."""
        if not self.activa:
            return False
        if self.fecha_expiracion and self.fecha_expiracion <= timezone.now():
            return False
        return True

    @staticmethod
    def _generar_pin_unico():
        while True:
            pin = f"{random.randint(0, 999999):06d}"
            if not Sesion.objects.filter(pin=pin).exists():
                return pin


class RegistroAsistencia(models.Model):
    estudiante = models.ForeignKey(
        Estudiante,
        on_delete=models.CASCADE,
        related_name="registros",
        verbose_name="Estudiante",
    )
    sesion = models.ForeignKey(
        Sesion,
        on_delete=models.CASCADE,
        related_name="asistencias",
        verbose_name="Sesión",
    )
    hora_registro = models.DateTimeField(auto_now_add=True, verbose_name="Hora de registro")

    class Meta:
        verbose_name = "Registro de asistencia"
        verbose_name_plural = "Registros de asistencia"
        ordering = ["hora_registro"]
        unique_together = ("estudiante", "sesion")

    def __str__(self):
        return f"{self.estudiante.nombre} -> {self.sesion}"
