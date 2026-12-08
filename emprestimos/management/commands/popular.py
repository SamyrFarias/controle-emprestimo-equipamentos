from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from emprestimos.models import Emprestimo, Equipamento


class Command(BaseCommand):
    help = "Popula o banco com 5 equipamentos e 18 empréstimos fictícios."

    def handle(self, *args, **opts):
        if Emprestimo.objects.exists() or Equipamento.objects.exists():
            self.stdout.write("O banco já tem dados; nada foi criado.")
            return
        hoje = timezone.localdate()
        d = lambda n: hoje - timedelta(days=n)

        eq = [Equipamento.objects.create(nome=n, patrimonio=p, descricao=ds) for n, p, ds in [
            ("Projetor Epson X41", "PAT-001", "Projetor com cabo HDMI"),
            ("Notebook Dell Latitude", "PAT-002", "i5, 8 GB de RAM"),
            ("Câmera Canon T7", "PAT-003", "Acompanha lente 18-55mm"),
            ("Caixa de som JBL", "PAT-004", "Bluetooth"),
            ("Tablet Samsung Tab A", "PAT-005", "Com capa protetora"),
        ]]
        nomes = ["Ana Souza", "Bruno Lima", "Carla Dias", "Diego Alves", "Elisa Rocha", "Felipe Costa",
                 "Gabriela Nunes", "Hugo Ramos", "Isabela Melo", "João Pereira", "Karen Silva", "Lucas Freitas"]

        # 13 devolvidos (históricos)
        for i in range(13):
            ini = d(60 - i * 4)
            Emprestimo.objects.create(
                equipamento=eq[i % 5], responsavel=nomes[i % 12], data_emprestimo=ini,
                devolucao_prevista=ini + timedelta(days=5), data_devolucao=ini + timedelta(days=4 + i % 3),
                status="devolvido", observacoes="Devolvido em bom estado.")
        # 3 emprestados (um atrasado)
        Emprestimo.objects.create(equipamento=eq[0], responsavel="Marcos Vieira", data_emprestimo=d(12),
                                  devolucao_prevista=d(5), status="emprestado", observacoes="Aula de campo.")
        Emprestimo.objects.create(equipamento=eq[1], responsavel="Natália Prado", data_emprestimo=d(2),
                                  devolucao_prevista=hoje + timedelta(days=5), status="emprestado")
        Emprestimo.objects.create(equipamento=eq[2], responsavel="Otávio Barros", data_emprestimo=d(1),
                                  devolucao_prevista=hoje + timedelta(days=3), status="emprestado")
        # 2 reservados
        Emprestimo.objects.create(equipamento=eq[3], responsavel="Paula Cardoso", data_emprestimo=hoje,
                                  devolucao_prevista=hoje + timedelta(days=2), status="reservado")
        Emprestimo.objects.create(equipamento=eq[4], responsavel="Rafael Teixeira", data_emprestimo=hoje,
                                  devolucao_prevista=hoje + timedelta(days=4), status="reservado")
        self.stdout.write(self.style.SUCCESS("Criados 5 equipamentos e 18 empréstimos."))
