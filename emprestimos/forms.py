from django import forms
from django.utils import timezone

from .models import Emprestimo, Equipamento


class EquipamentoForm(forms.ModelForm):
    class Meta:
        model = Equipamento
        fields = ["nome", "patrimonio", "descricao"]
        widgets = {"descricao": forms.Textarea(attrs={"rows": 3})}

    def clean_patrimonio(self):
        return self.cleaned_data["patrimonio"].strip().upper()


class EmprestimoForm(forms.ModelForm):
    class Meta:
        model = Emprestimo
        fields = ["equipamento", "responsavel", "data_emprestimo", "devolucao_prevista", "observacoes"]
        widgets = {
            "data_emprestimo": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "devolucao_prevista": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "observacoes": forms.Textarea(attrs={"rows": 3}),
        }

    # Validação customizada 1: nome e sobrenome.
    def clean_responsavel(self):
        valor = " ".join(self.cleaned_data["responsavel"].split())
        if len(valor.split()) < 2:
            raise forms.ValidationError("Informe nome e sobrenome do responsável.")
        return valor

    # Validação customizada 2: data não pode ser futura.
    def clean_data_emprestimo(self):
        data = self.cleaned_data["data_emprestimo"]
        if data > timezone.localdate():
            raise forms.ValidationError("A data do empréstimo não pode ser futura.")
        return data

    def clean(self):
        dados = super().clean()
        inicio = dados.get("data_emprestimo")
        fim = dados.get("devolucao_prevista")
        equipamento = dados.get("equipamento")

        if inicio and fim and fim < inicio:
            self.add_error("devolucao_prevista", "A devolução prevista não pode ser anterior ao empréstimo.")

        # Regra 1: um equipamento não pode ter dois empréstimos ativos ao mesmo tempo.
        if equipamento:
            conflito = (
                Emprestimo.objects.filter(equipamento=equipamento, status__in=Emprestimo.STATUS_ATIVOS)
                .exclude(pk=self.instance.pk)
                .exists()
            )
            if conflito:
                self.add_error(
                    "equipamento",
                    "Este equipamento já está reservado ou emprestado. Registre a devolução antes de um novo empréstimo.",
                )
        return dados
