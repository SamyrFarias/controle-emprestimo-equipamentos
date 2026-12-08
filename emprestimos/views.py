import json

from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import EmprestimoForm, EquipamentoForm
from .models import Emprestimo, Equipamento

STATUS_VALIDOS = dict(Emprestimo.STATUS_CHOICES)


def inicio(request):
    hoje = timezone.localdate()
    total = Emprestimo.objects.count()
    por_status = [
        {"valor": valor, "rotulo": rotulo, "total": Emprestimo.objects.filter(status=valor).count()}
        for valor, rotulo in Emprestimo.STATUS_CHOICES
    ]
    atrasados = Emprestimo.objects.filter(status="emprestado", devolucao_prevista__lt=hoje).count()
    recentes = Emprestimo.objects.select_related("equipamento").order_by("-data_emprestimo", "-id")[:5]
    return render(request, "emprestimos/inicio.html", {
        "total": total, "por_status": por_status, "atrasados": atrasados, "recentes": recentes,
    })


def lista(request):
    emprestimos = Emprestimo.objects.select_related("equipamento")
    q = request.GET.get("q", "").strip()
    status = request.GET.get("status", "")
    equipamento = request.GET.get("equipamento", "")

    if q:
        emprestimos = emprestimos.filter(responsavel__icontains=q)       # busca parcial
    if status in STATUS_VALIDOS:
        emprestimos = emprestimos.filter(status=status)                  # filtro por estado
    if equipamento.isdigit():
        emprestimos = emprestimos.filter(equipamento_id=equipamento)     # filtro por cadastro
    emprestimos = emprestimos.order_by("-data_emprestimo", "-id")        # mais recente primeiro

    return render(request, "emprestimos/lista.html", {
        "emprestimos": emprestimos, "equipamentos": Equipamento.objects.all(),
        "status_choices": Emprestimo.STATUS_CHOICES,
        "q": q, "status": status, "equipamento": equipamento,
    })


def detalhe(request, pk):
    emprestimo = get_object_or_404(Emprestimo.objects.select_related("equipamento"), pk=pk)
    return render(request, "emprestimos/detalhe.html", {
        "e": emprestimo, "status_choices": Emprestimo.STATUS_CHOICES,
    })


def criar(request):
    form = EmprestimoForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        emprestimo = form.save()
        messages.success(request, "Empréstimo cadastrado com sucesso.")
        return redirect("detalhe", pk=emprestimo.pk)
    return render(request, "emprestimos/formulario.html", {"form": form, "titulo": "Novo empréstimo"})


def editar(request, pk):
    emprestimo = get_object_or_404(Emprestimo, pk=pk)
    # Regra 2: empréstimo devolvido não pode ser editado.
    if emprestimo.status == "devolvido":
        messages.error(request, "Empréstimos devolvidos não podem ser editados.")
        return redirect("detalhe", pk=pk)
    form = EmprestimoForm(request.POST or None, instance=emprestimo)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Empréstimo atualizado.")
        return redirect("detalhe", pk=pk)
    return render(request, "emprestimos/formulario.html", {"form": form, "titulo": "Editar empréstimo"})


def excluir(request, pk):
    emprestimo = get_object_or_404(Emprestimo, pk=pk)
    if request.method == "POST":
        emprestimo.delete()
        messages.success(request, "Empréstimo excluído.")
        return redirect("lista")
    return render(request, "emprestimos/confirmar_exclusao.html", {"e": emprestimo})


@require_POST
def mudar_status(request, pk):
    emprestimo = get_object_or_404(Emprestimo, pk=pk)
    novo = request.POST.get("status")
    if emprestimo.status == "devolvido":  # Regra 2 (também vale para o status)
        messages.error(request, "Este empréstimo já foi devolvido e não pode mais ser alterado.")
    elif novo not in STATUS_VALIDOS:
        messages.error(request, "Status inválido.")
    else:
        emprestimo.status = novo
        emprestimo.save()  # a data de devolução é preenchida no save() do modelo
        messages.success(request, f"Status alterado para {STATUS_VALIDOS[novo]}.")
    return redirect("detalhe", pk=pk)


def equipamentos(request):
    return render(request, "emprestimos/equipamentos.html", {"equipamentos": Equipamento.objects.all()})


def equipamento_criar(request):
    form = EquipamentoForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Equipamento cadastrado.")
        return redirect("equipamentos")
    return render(request, "emprestimos/formulario.html", {"form": form, "titulo": "Novo equipamento"})


# ---------------- Desafio extra: API JSON ----------------

def serializar(e):
    """O Model não vai direto para JSON: montamos um dicionário só com tipos simples."""
    return {
        "id": e.id,
        "equipamento": e.equipamento.nome,
        "responsavel": e.responsavel,
        "data_emprestimo": e.data_emprestimo.isoformat(),
        "devolucao_prevista": e.devolucao_prevista.isoformat(),
        "status": e.status,
        "status_rotulo": e.get_status_display(),
    }


def api_emprestimos(request):
    emprestimos = Emprestimo.objects.select_related("equipamento").order_by("-data_emprestimo", "-id")
    status = request.GET.get("status")
    if status:
        if status not in STATUS_VALIDOS:
            return JsonResponse({"erro": "Status inválido."}, status=400)
        emprestimos = emprestimos.filter(status=status)
    return JsonResponse([serializar(e) for e in emprestimos], safe=False)


@require_POST
def api_criar(request):
    try:
        dados = json.loads(request.body)
    except ValueError:
        return JsonResponse({"erro": "JSON inválido."}, status=400)
    if not isinstance(dados, dict):
        return JsonResponse({"erro": "Envie um objeto JSON."}, status=400)
    form = EmprestimoForm(dados)  # mesma validação do formulário HTML
    if form.is_valid():
        return JsonResponse(serializar(form.save()), status=201)
    return JsonResponse({"erros": {c: list(m) for c, m in form.errors.items()}}, status=400)


def api_pagina(request):
    return render(request, "emprestimos/api.html", {
        "equipamentos": Equipamento.objects.all(), "status_choices": Emprestimo.STATUS_CHOICES,
    })
