from django.urls import path

from . import views

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("emprestimos/", views.lista, name="lista"),
    path("emprestimos/novo/", views.criar, name="criar"),
    path("emprestimos/<int:pk>/", views.detalhe, name="detalhe"),
    path("emprestimos/<int:pk>/editar/", views.editar, name="editar"),
    path("emprestimos/<int:pk>/excluir/", views.excluir, name="excluir"),
    path("emprestimos/<int:pk>/status/", views.mudar_status, name="mudar_status"),
    path("equipamentos/", views.equipamentos, name="equipamentos"),
    path("equipamentos/novo/", views.equipamento_criar, name="equipamento_criar"),
    path("api/emprestimos/", views.api_emprestimos, name="api_emprestimos"),
    path("api/emprestimos/criar/", views.api_criar, name="api_criar"),
    path("api/pagina/", views.api_pagina, name="api_pagina"),
]
