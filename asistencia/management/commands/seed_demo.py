"""Pobla la base de datos con datos de demostración para probar SCAE.

Uso:
    python manage.py seed_demo
"""

from django.core.management.base import BaseCommand

from asistencia.models import Curso, Estudiante


class Command(BaseCommand):
    help = "Crea cursos y estudiantes de ejemplo para probar SCAE."

    def handle(self, *args, **options):
        cursos = [
            "Programación Web",
            "Base de Datos",
            "Redes y Comunicaciones",
            "Matemática Aplicada",
            "Inglés Técnico",
        ]
        for nombre in cursos:
            Curso.objects.get_or_create(nombre=nombre)

        estudiantes = [
            ("María Flores Quispe", "12345678"),
            ("Carlos Quispe Rojas", "87654321"),
            ("Ana Condori Puma", "24681357"),
            ("Luis Huamán García", "13579246"),
            ("Rosa Mamani Torres", "11223344"),
            ("Jorge Ccahuana Díaz", "99887766"),
        ]
        for nombre, dni in estudiantes:
            Estudiante.objects.get_or_create(nombre=nombre, dni=dni)

        self.stdout.write(
            self.style.SUCCESS(
                "Datos de demostración creados: "
                f"{Curso.objects.count()} cursos y {Estudiante.objects.count()} estudiantes."
            )
        )
