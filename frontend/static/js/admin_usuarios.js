(function () {
    var selectorRol = document.getElementById("rol");
    if (!selectorRol) {
        return;
    }

    function actualizarCampos() {
        var rol = selectorRol.value;
        document.getElementById("campo-estudiante").hidden = rol !== "estudiante";
        document.getElementById("campo-especialidad").hidden = rol !== "docente";
    }

    selectorRol.addEventListener("change", actualizarCampos);
    actualizarCampos();
})();