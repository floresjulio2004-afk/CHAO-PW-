document.addEventListener("DOMContentLoaded", function () {
    var meta = document.querySelector('meta[name="csrf-token"]');
    if (!meta) {
        return;
    }
    document.querySelectorAll("form").forEach(function (formulario) {
        if (formulario.method.toLowerCase() !== "post") {
            return;
        }
        var campo = document.createElement("input");
        campo.type = "hidden";
        campo.name = "csrf_token";
        campo.value = meta.content;
        formulario.appendChild(campo);
    });
});