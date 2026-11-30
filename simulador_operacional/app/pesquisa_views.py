from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.http import Http404
from django.shortcuts import redirect
from django.urls import reverse
from django.views.decorators.http import require_POST

from app.models import Rodada
from app.services.pesquisa_mercado import comprar_pesquisa


@login_required
@require_POST
def comprar_pesquisa_mercado(request, rodada_pk):
    from app.views import obter_grupo_do_usuario

    grupo = obter_grupo_do_usuario(request.user)
    if grupo is None:
        raise PermissionDenied
    rodada = Rodada.objects.filter(pk=rodada_pk, jogo_id=grupo.jogo_id).first()
    if rodada is None:
        raise Http404

    parametros = {"rodada": rodada.numero}
    try:
        cidade_id = int(request.POST.get("cidade", ""))
        if cidade_id <= 0 or cidade_id >= 2**63:
            raise ValueError
    except ValueError:
        messages.error(request, "Selecione uma praça de destino.")
    else:
        parametros["praca"] = cidade_id
        try:
            _, nova_compra = comprar_pesquisa(grupo, rodada.pk, cidade_id, request.user)
        except ValidationError as erro:
            messages.error(request, erro.messages[0])
        else:
            if nova_compra:
                messages.success(request, "Pesquisa de mercado contratada. O relatório está disponível para a equipe.")

    return redirect(f"{reverse('decisoes_rodada')}?{urlencode(parametros)}#etapa-distribuicao")
