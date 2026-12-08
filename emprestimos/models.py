from django.db import models
from django.utils import timezone


class Equipamento(models.Model):
    nome = models.CharField(max_length=100)
    patrimonio = models.CharField(
        "patrimônio",
        max_length=20,
        unique=True,
        error_messages={"unique": "Já existe um equipamento com este código de patrimônio."},
    )
    descricao = models.TextField("descrição", blank=True)

    class Meta:
        ordering = ["nome"]

    def __str__(self):
        return f"{self.nome} ({self.patrimonio})"


class Emprestimo(models.Model):
    STATUS_CHOICES = [
        ("reservado", "Reservado"),
        ("emprestado", "Emprestado"),
        ("devolvido", "Devolvido"),
    ]
    STATUS_ATIVOS = ("reservado", "emprestado")

    equipamento = models.ForeignKey(
        Equipamento, on_delete=models.PROTECT, related_name="emprestimos"
    )
    responsavel = models.CharField("responsável", max_length=120)
    data_emprestimo = models.DateField("data do empréstimo", default=timezone.localdate)
    devolucao_prevista = models.DateField("devolução prevista")
    data_devolucao = models.DateField("data da devolução", null=True, blank=True, editable=False)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="reservado")
    observacoes = models.TextField("observações", blank=True)

    class Meta:
        ordering = ["-data_emprestimo", "-id"]

    def __str__(self):
        return f"{self.equipamento.nome} -> {self.responsavel}"

    def save(self, *args, **kwargs):
        # Regra 3: ao devolver, a data de devolução é registrada automaticamente.
        if self.status == "devolvido" and self.data_devolucao is None:
            self.data_devolucao = timezone.localdate()
        super().save(*args, **kwargs)

    @property
    def esta_atrasado(self):
        return self.status == "emprestado" and self.devolucao_prevista < timezone.localdate()
