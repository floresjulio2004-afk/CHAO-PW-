from urllib.parse import urlparse
from flask import Blueprint, redirect, request, session, url_for


def crear_blueprint_tema(tema_service):
    bp = Blueprint("tema", __name__)


    def destino_seguro():
        """Vuelve a la página anterior, pero solo si es de este mismo sitio."""
        anterior = request.referrer
        if anterior and urlparse(anterior).netloc == request.host:
            return anterior
        return url_for("perfil")


    @bp.route("/tema", methods=["POST"])
    def cambiar():
        if "id" not in session:
            return redirect(url_for("login"))
        try:
            session["tema"] = tema_service.cambiar_tema(
                session["id"],
                request.form.get("tema", "")
            )
        except ValueError:
            pass
        return redirect(destino_seguro())


    return bp