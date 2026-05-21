import json

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_POST

from .services import DEFAULT_PRECIOS, resolver_asignacion


@ensure_csrf_cookie
@require_GET
def index(request):
    return render(
        request,
        "index.html",
        {
            "default_precios_json": json.dumps(DEFAULT_PRECIOS),
        },
    )


@require_POST
def ejecutar(request):
    try:
        payload = json.loads(request.body.decode("utf-8")) if request.body else {}
    except json.JSONDecodeError:
        return JsonResponse({"error": "JSON invalido"}, status=400)

    precios = payload.get("precios", {})
    resultado = resolver_asignacion(precios)

    if resultado is None:
        return JsonResponse({"error": "No se encontro solucion"}, status=400)

    return JsonResponse(resultado)
