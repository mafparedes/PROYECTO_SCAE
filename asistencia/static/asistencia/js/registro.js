/* ============================================================
   SCAE - Portal del estudiante (validación en tiempo real)
   ============================================================ */

(function () {
    "use strict";

    var csrf = document.querySelector("[name=csrfmiddlewaretoken]").value;
    var urls = window.SCAE_URLS || {
        validar_pin: "/api/validar-pin/",
        validar_dni: "/api/validar-dni/",
        registrar: "/api/registrar-asistencia/",
    };

    var pantallas = {
        pin: document.getElementById("pantalla-pin"),
        dni: document.getElementById("pantalla-dni"),
        nombre: document.getElementById("pantalla-nombre"),
        exito: document.getElementById("pantalla-exito"),
    };

    var estado = {
        sesionId: null,
        curso: "",
        pin: "",
        dni: "",
        nombre: "",
    };

    function ocultarTodas() {
        Object.keys(pantallas).forEach(function (k) {
            pantallas[k].classList.add("hidden");
        });
    }

    function mostrarPantalla(nombre) {
        ocultarTodas();
        pantallas[nombre].classList.remove("hidden");
        pantallas[nombre].classList.add("animate-pop-in");
    }

    function setError(idInput, idMensaje, mensaje) {
        document.getElementById(idInput).classList.add("input-error");
        var box = document.getElementById(idMensaje);
        box.textContent = mensaje;
        box.classList.remove("hidden");
    }

    function limpiarError(idInput, idMensaje) {
        document.getElementById(idInput).classList.remove("input-error");
        document.getElementById(idMensaje).classList.add("hidden");
    }

    function obtenerToken() {
        var nombre = "csrftoken";
        var match = document.cookie.match(new RegExp("(^| )" + nombre + "=([^;]+)"));
        return match ? decodeURIComponent(match[2]) : csrf;
    }

    function enviar(url, datos) {
        return fetch(url, {
            method: "POST",
            headers: {
                "X-CSRFToken": obtenerToken(),
                "X-Requested-With": "XMLHttpRequest",
            },
            body: new URLSearchParams(datos),
        }).then(function (r) {
            return r.json().then(function (data) {
                return { status: r.status, data: data };
            });
        });
    }

    /* ------------------ PASO 1: PIN ------------------ */

    var inputPin = document.getElementById("pin");
    var btnPin = document.getElementById("btn-validar-pin");

    function soloDigitos(e) {
        this.value = this.value.replace(/\D/g, "").slice(0, 6);
    }

    function validarPin() {
        var pin = inputPin.value.trim();
        limpiarError("pin", "msg-pin");
        if (pin.length !== 6) {
            setError("pin", "msg-pin", "El PIN debe tener exactamente 6 dígitos.");
            return;
        }
        btnPin.disabled = true;
        btnPin.textContent = "VALIDANDO...";
        enviar(urls.validar_pin, { pin: pin }).then(function (r) {
            btnPin.disabled = false;
            btnPin.textContent = "VALIDAR PIN";
            var data = r.data;
            if (!data.existe) {
                setError("pin", "msg-pin", "PIN NO ENCONTRADO. Verifícalo con tu docente.");
                inputPin.value = "";
                inputPin.focus();
                return;
            }
            if (!data.activa) {
                setError("pin", "msg-pin", "SESIÓN CERRADA O EXPIRADA. Pide un PIN nuevo.");
                inputPin.value = "";
                inputPin.focus();
                return;
            }
            estado.sesionId = data.sesion_id;
            estado.curso = data.curso;
            estado.pin = pin;
            document.getElementById("info-curso").textContent = data.curso;
            mostrarPantalla("dni");
            document.getElementById("dni").focus();
        });
    }

    btnPin.addEventListener("click", validarPin);
    inputPin.addEventListener("input", soloDigitos);
    inputPin.addEventListener("keydown", function (e) {
        if (e.key === "Enter") {
            e.preventDefault();
            validarPin();
        }
    });

    /* ------------------ PASO 2: DNI ------------------ */

    var inputDni = document.getElementById("dni");
    var btnDni = document.getElementById("btn-validar-dni");

    function validarDni() {
        var dni = inputDni.value.trim();
        limpiarError("dni", "msg-dni");
        if (!/^\d{8}$/.test(dni)) {
            setError("dni", "msg-dni", "El DNI debe tener exactamente 8 dígitos.");
            return;
        }
        btnDni.disabled = true;
        btnDni.textContent = "VERIFICANDO...";
        enviar(urls.validar_dni, { dni: dni }).then(function (r) {
            btnDni.disabled = false;
            btnDni.textContent = "VERIFICAR DNI";
            var data = r.data;
            if (!data.valido) {
                setError("dni", "msg-dni", "El DNI solo puede contener números.");
                return;
            }
            estado.dni = dni;
            if (data.existe) {
                estado.nombre = data.nombre;
                document.getElementById("nombre-identificado").textContent = data.nombre;
                document.getElementById("btn-confirmar").textContent =
                    "CONFIRMAR COMO " + data.nombre.toUpperCase();
                mostrarPantalla("nombre");
            } else {
                mostrarPantalla("nombre");
                document.getElementById("nombre-identificado").textContent =
                    "Tu DNI no está en la lista.";
                document.getElementById("campo-nombre").classList.remove("hidden");
                document.getElementById("btn-confirmar").textContent = "REGISTRARME Y CONFIRMAR";
                document.getElementById("nombre-nuevo").focus();
            }
        });
    }

    btnDni.addEventListener("click", validarDni);
    inputDni.addEventListener("input", function () {
        this.value = this.value.replace(/\D/g, "").slice(0, 8);
    });
    inputDni.addEventListener("keydown", function (e) {
        if (e.key === "Enter") {
            e.preventDefault();
            validarDni();
        }
    });

    /* ------------------ PASO 3: CONFIRMAR ------------------ */

    var btnConfirmar = document.getElementById("btn-confirmar");

    function confirmar() {
        var payload = { pin: estado.pin, dni: estado.dni };
        var inputNombre = document.getElementById("nombre-nuevo");
        var nombreNuevo = inputNombre.value.trim();
        if (!pantallas.nombre.classList.contains("hidden")) {
            if (estado.nombre) {
                payload.nombre = estado.nombre;
            } else {
                if (nombreNuevo.length < 3) {
                    setError("nombre-nuevo", "msg-nombre", "Escribe tu nombre completo.");
                    return;
                }
                payload.nombre = nombreNuevo;
                estado.nombre = nombreNuevo;
            }
        }
        btnConfirmar.disabled = true;
        btnConfirmar.textContent = "REGISTRANDO...";
        enviar(urls.registrar, payload).then(function (r) {
            var data = r.data;
            if (data.ok) {
                document.getElementById("exito-nombre").textContent = data.nombre;
                document.getElementById("exito-curso").textContent = data.curso;
                document.getElementById("exito-hora").textContent = "HORA: " + data.hora;
                document.getElementById("exito-pin").textContent = estado.pin;
                mostrarPantalla("exito");
            } else {
                btnConfirmar.disabled = false;
                btnConfirmar.textContent = "INTENTAR DE NUEVO";
                var mensaje = data.mensaje || "Ocurrió un error inesperado.";
                if (r.status === 409) {
                    setError("dni", "msg-dni", mensaje);
                    mostrarPantalla("dni");
                } else {
                    var box = document.getElementById("msg-final");
                    box.textContent = mensaje;
                    box.classList.remove("hidden");
                    pantallas.nombre.scrollIntoView({ behavior: "smooth" });
                }
            }
        });
    }

    btnConfirmar.addEventListener("click", confirmar);
    document.getElementById("nombre-nuevo").addEventListener("keydown", function (e) {
        if (e.key === "Enter") {
            e.preventDefault();
            confirmar();
        }
    });

    /* ------------------ Volver / reiniciar ------------------ */

    document.querySelectorAll("[data-volver-pin]").forEach(function (btn) {
        btn.addEventListener("click", function () {
            limpiarError("dni", "msg-dni");
            document.getElementById("campo-nombre").classList.add("hidden");
            document.getElementById("nombre-nuevo").value = "";
            document.getElementById("msg-final").classList.add("hidden");
            document.getElementById("exito-pin").textContent = "";
            estado.sesionId = null;
            estado.curso = "";
            estado.pin = "";
            estado.dni = "";
            estado.nombre = "";
            mostrarPantalla("pin");
            inputPin.focus();
        });
    });
})();
