from functools import partial

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views.decorators.http import require_POST

from .models import Rodada
from .services.operacao_piloto import comprar_treinamento, contratar_armazenagem, contratar_projeto_setorial
from .views import obter_grupo_do_usuario


def _registrar(request, rodada_pk, contratar, confirmacao):
    grupo = obter_grupo_do_usuario(request.user)
    if not grupo or not grupo.jogo_id:
        raise Http404
    rodada = get_object_or_404(Rodada, pk=rodada_pk, jogo_id=grupo.jogo_id)
    try:
        contratar(grupo=grupo, rodada=rodada, usuario=request.user)
    except ValidationError as erro:
        messages.error(request, " ".join(erro.messages))
    else:
        messages.success(request, confirmacao)
    return redirect(f"{reverse('decisoes_rodada')}?rodada={rodada.numero}#etapa-investimentos")


@login_required
@require_POST
def contratar_treinamento(request, rodada_pk):
    return _registrar(request, rodada_pk, comprar_treinamento, "Treinamento registrado para esta rodada.")


@login_required
@require_POST
def contratar_infraestrutura(request, rodada_pk):
    return _registrar(request, rodada_pk, contratar_armazenagem, "Projeto registrado. A operação inicia na próxima rodada.")


@login_required
@require_POST
def contratar_setor(request, rodada_pk, setor):
    return _registrar(
        request, rodada_pk,
        partial(
            contratar_projeto_setorial, setor=setor,
            linha_id=request.POST.get("linha"), praca_id=request.POST.get("praca"),
        ),
        "Projeto registrado. A melhoria entra em operação na próxima rodada.",
    )
