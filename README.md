# 🎮 SCAE — Sistema de Control de Asistencias de Estudiantes

> *"Del papel a la nube: asistencias verificables en segundos."*

![Django](https://img.shields.io/badge/Django-4.2-green)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![SQLite](https://img.shields.io/badge/SQLite-3-orange)
![Tailwind](https://img.shields.io/badge/Tailwind_CSS-3-38bdf8)
![Licencia](https://img.shields.io/badge/Licencia-MIT-purple)

---

## 📌 Descripción

**SCAE** es una plataforma web integral desarrollada como **Proyecto de Innovación Tecnológica**
para el **IESTP "José María Arguedas" — Puquio**. Nace para resolver la problemática del método
tradicional de control de asistencia en papel, que genera **errores de registro, suplantación de
identidad y pérdida de tiempo lectivo**.

La solución reemplaza la planilla física por un flujo digital, ágil y verificable:

1. 🧑‍🏫 El **docente** inicia una sesión de clase y el sistema genera un **PIN único de 6 dígitos**.
2. 📱 El **estudiante** ingresa el PIN y su **DNI** desde su celular para validar su identidad.
3. ✅ La asistencia queda **registrada al instante** con fecha y hora exacta, sin duplicados.
4. 📊 El docente consulta el historial en vivo y exporta **reportes CSV**.

Naturaleza del proyecto: **Innovación de Proceso mediante tecnología.**

---

## 🧱 Stack Tecnológico

| Capa           | Tecnología                                        |
|----------------|---------------------------------------------------|
| Backend        | **Python 3.10+ / Django 4.2**                      |
| Base de datos  | **SQLite** (configurable a PostgreSQL/MySQL)      |
| Frontend       | **Tailwind CSS** + CSS personalizado (glow/glass) |
| Estilos        | Dark Mode gamer — `#050505`, `#7b2cbf`, `#9d4edd` |
| Interacción    | JavaScript vanilla (validación en tiempo real)    |
| Reportes       | Exportación CSV nativa                            |

---

## 🚀 Instalación rápida (Windows)

Requisitos: **Python 3.10 o superior** instalado y agregado al PATH.

```powershell
# 1. Clonar el repositorio
git clone https://github.com/tu-usuario/PROYECTO_SCAE.git
cd PROYECTO_SCAE

# 2. Crear y activar un entorno virtual
python -m venv venv
venv\Scripts\activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Aplicar migraciones a la base de datos
python manage.py migrate

# 5. (Opcional) Cargar datos de demostración: 5 cursos y 6 estudiantes
python manage.py seed_demo

# 6. Crear un superusuario para el panel de administración
python manage.py createsuperuser

# 7. Levantar el servidor de desarrollo
python manage.py runserver
```

Abre **http://127.0.0.1:8000/** 🎉

---

## 🧭 Rutas principales

| Ruta                            | Descripción                                            |
|---------------------------------|--------------------------------------------------------|
| `/`                             | Landing page con la propuesta de valor                 |
| `/registrar/`                   | Portal del estudiante (PIN → DNI → confirmación)       |
| `/docente/`                     | Panel del docente: cursos, sesiones e historial        |
| `/docente/sesion/<id>/`         | Pantalla gigante del PIN + asistencia en vivo          |
| `/docente/sesion/<id>/eliminar/`| Elimina una sesión y sus asistencias (cascada)         |
| `/asistencia/<id>/eliminar/`    | Elimina un registro puntual de asistencia              |
| `/docente/limpiar-sistema/`     | Opción nuclear: vacía asistencias, caché y sesiones    |
| `/docente/reporte/sesion/<id>/` | Reporte CSV de una sesión                              |
| `/docente/reporte/global/`      | Reporte CSV global de todas las asistencias            |
| `/admin/`                       | Panel de administración (cursos, estudiantes, sesiones)|

---

## 🧩 Arquitectura

```
PROYECTO_SCAE/
│
├── manage.py                     # Punto de entrada de Django
├── requirements.txt
├── db.sqlite3                    # Base de datos SQLite
│
├── scae_project/                 # Configuración del proyecto
│   ├── settings.py               # es-pe · America/Lima · SQLite
│   ├── urls.py                   # Enrutador raíz
│   └── wsgi.py / asgi.py
│
└── asistencia/                   # Aplicación principal (módulo SCAE)
    ├── models.py                 # Estudiante · Curso · Sesion · RegistroAsistencia
    ├── views.py                  # Vistas públicas, API JSON y reportes
    ├── urls.py                   # Enrutador de la app
    ├── admin.py                  # Administración de los 4 modelos
    ├── tests.py                  # Suite de pruebas (11 tests)
    ├── management/commands/seed_demo.py   # Datos de demostración
    ├── migrations/
    ├── static/asistencia/
    │   ├── css/styles.css        # Tema gamer: glow, glassmorphism, animaciones
    │   └── js/registro.js        # Validación en tiempo real del estudiante
    └── templates/asistencia/
        ├── base.html             # Layout oscuro con navbar y footer
        ├── home.html             # Landing page
        ├── registro.html         # Portal del estudiante (4 pasos)
        ├── panel_docente.html    # Dashboard del docente
        └── sesion_detalle.html   # PIN gigante + lista en vivo
```

### 🗄️ Modelo de datos

- **Estudiante** — Nombre completo y DNI (8 dígitos, único, validado).
- **Curso** — Unidad didáctica (ej. "Programación Web").
- **Sesion** — Relación con `Curso`, fecha de creación, **PIN de 6 dígitos generado
  automáticamente**, duración configurable y **expiración automática**. Se puede cerrar/reactivar
  manualmente.
- **RegistroAsistencia** — Relación `Estudiante`–`Sesion` con marca de tiempo.
  `unique_together` impide asistencias duplicadas.

### 🔄 Flujo de trabajo

```
┌────────────┐   inicia sesión   ┌──────────────────────────┐
│  DOCENTE   │ ─────────────────▶│  Sesion + PIN único 6 díg.│
└────────────┘                   └────────────┬─────────────┘
                                              │ proyecta el PIN
                                              ▼
┌────────────┐   PIN + DNI    ┌──────────────────────────┐
│ ESTUDIANTE │ ──────────────▶│  Validación en tiempo real│
└────────────┘   (celular)    └────────────┬─────────────┘
                                           ▼
                          RegistroAsistencia (fecha y hora)
                                           │
                                           ▼
                        Reportes CSV por sesión y globales
```

---

## 🕹️ Módulos implementados

### Módulo 1 — Experiencia del docente 🧑‍🏫
- Dashboard con unidades didácticas y botón **"INICIAR SESIÓN DE CLASE"**.
- Generación de **PIN de 6 dígitos** mostrado en una **pantalla gigante** con estética
  *"Misión Iniciada"*, resplandor morado y cuenta regresiva de expiración.
- Tabla de historial con chips de PIN neón, estados activa/cerrada y efectos hover.
- Cierre/reactivación manual de sesiones y descarga de reportes CSV.

### Módulo 2 — Experiencia del estudiante 🎯
- Interfaz ultra-limpia con tarjeta central de **resplandor morado** (glassmorphism).
- Input de PIN con números grandes (tipografía Orbitron, tracking amplio).
- **Validación en tiempo real**:
  - PIN inexistente o sesión cerrada → **alerta neón roja** con animación de shake.
  - PIN correcto → solicita DNI y muestra el curso de la sesión.
  - DNI válido → confirma con un **check morado** y pantalla "¡Nivel Superado!".
- Auto-registro de estudiantes nuevos (si el DNI no figura en la lista).

### Módulo 3 — Inteligencia y UX ⚡
- Los PIN **expiran automáticamente** según la duración configurada (30–240 min).
- Desactivación manual por el docente en cualquier momento.
- Diseño **mobile-first** y responsive con Tailwind CSS.
- Animaciones suaves de entrada, `prefers-reduced-motion` respetado.

### Módulo 4 — Gestión total de datos y mantenimiento 🧹
- **CRUD completo**: eliminar una sesión borra en cascada todas sus asistencias
  (`on_delete=models.CASCADE` en `Sesion→Curso` y `RegistroAsistencia→Sesion/Estudiante`),
  sin dejar datos huérfanos en SQLite.
- Eliminación **puntual** de un registro de asistencia (por ejemplo, si hubo un error).
- **"ZONA DE PELIGRO"** en el panel docente con estética de neón rojo/morado:
  - Botones de **papelera** en cada fila del historial y en cada asistencia,
    siempre protegidos por un mensaje de confirmación (`confirm()`).
  - **Opción nuclear "Vaciar sistema"**: elimina todas las asistencias, limpia el
    **caché de Django** y **expira las sesiones de usuario** (cookies del navegador invalidadas).
- Mantenimiento preventivo de base de datos: el sistema nunca deja basura digital.

---

## 🧪 Pruebas

```powershell
python manage.py test asistencia
```

Incluye 11 pruebas: generación de PIN, expiración de sesiones, bloqueo de duplicados
y flujo completo de la API del estudiante.

---

## 📁 Reportes

Los reportes se exportan en **CSV** (compatible con Excel) e incluyen encabezado con los
datos de la sesión (curso, PIN, fecha) y la lista ordenada de estudiantes con hora exacta.

---

## 🛠️ Personalización

- **Paleta de colores:** edita las variables CSS en `asistencia/static/asistencia/css/styles.css`
  (`--scae-*`) y la paleta `scae` en `base.html`.
- **Duración por defecto del PIN:** campo `duracion_minutos` del modelo `Sesion`.
- **Otras bases de datos:** cambia el bloque `DATABASES` en `scae_project/settings.py`.

---

## 📄 Licencia

MIT © mafparedes. Proyecto de Innovación Tecnológica.
