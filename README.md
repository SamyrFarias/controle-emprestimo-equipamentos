# Controle de Empréstimo de Equipamentos

## Sobre o projeto

Este projeto foi desenvolvido para a disciplina de Programação Web, na Unidade II, com o objetivo de aplicar os conceitos de desenvolvimento back-end utilizando Django.

A proposta surgiu de uma situação comum em laboratórios e escolas: o controle de equipamentos emprestados costuma ser feito em papel ou planilhas, o que pode dificultar a consulta sobre quem está com cada item e quais empréstimos estão em atraso.

Para organizar esse processo, desenvolvi um sistema que permite cadastrar equipamentos e acompanhar reservas, empréstimos e devoluções.

## Identificação

- **Projeto:** Controle de Empréstimo de Equipamentos
- **Desenvolvimento:** Samyr Farias
- **Disciplina:** Programação Web — Unidade II
- **Curso/Turma:** CCO — 6º período
- **Tecnologia principal:** Python com Django

## Como o sistema está organizado

O sistema trabalha principalmente com dois modelos:

- **Equipamento:** guarda o nome, o número de patrimônio e a descrição do item. O patrimônio é único para evitar cadastros duplicados.
- **Empréstimo:** registra o equipamento, o responsável, as datas, o status e as observações relacionadas à movimentação.

Um equipamento pode aparecer em vários registros de empréstimo ao longo do tempo. Para manter esse histórico, utilizei `on_delete=PROTECT`. Assim, o cadastro de um equipamento não pode ser excluído enquanto houver empréstimos relacionados a ele.

## Funcionalidades

No desenvolvimento, implementei as seguintes funcionalidades:

- Painel inicial com indicadores sobre os empréstimos;
- Consulta, cadastro, edição e exclusão de empréstimos, com confirmação antes da exclusão;
- Visualização dos detalhes de cada empréstimo;
- Alteração de status por meio de um formulário na página de detalhes;
- Busca pelo nome do responsável;
- Filtros por status e equipamento;
- Ordenação dos registros, começando pelos mais recentes;
- Listagem e cadastro de equipamentos;
- API que disponibiliza os empréstimos em JSON e permite consultar, filtrar e cadastrar registros;
- Página que utiliza `fetch` para consumir os dados da API.

## Regras de funcionamento

Também defini algumas regras para evitar inconsistências nos registros:

1. **Um equipamento não pode ter dois empréstimos ativos ao mesmo tempo.** Para essa validação, considero como ativos os status `reservado` e `emprestado`.
2. **Um empréstimo já devolvido não pode ser editado nem ter o status alterado.** Dessa forma, o registro da devolução permanece preservado.
3. **A data de devolução é preenchida automaticamente** quando o empréstimo passa para o status de devolvido.

Além dessas regras, os formulários verificam se o responsável informou nome e sobrenome, se a data do empréstimo não está no futuro e se a data prevista para devolução não é anterior à data do empréstimo.

## Decisões técnicas

Durante a implementação, algumas escolhas ajudaram a manter o código organizado e as regras concentradas em seus devidos lugares:

- **`on_delete=PROTECT`:** escolhi essa opção para preservar os registros antigos de empréstimos e impedir que sejam apagados junto com um equipamento.
- **Validações no formulário:** concentrei as verificações no `EmprestimoForm`. A API também reaproveita esse formulário, evitando manter a mesma regra em dois lugares.
- **Alteração de status por POST:** usei um formulário para essa ação, em vez de um link. Assim, uma simples abertura de endereço não altera os dados.
- **Data de devolução no model:** o preenchimento acontece no método `save()`, para que a regra seja aplicada independentemente de onde o registro for atualizado.
- **Status separado do formulário de edição:** deixei a mudança de status em uma ação própria, facilitando o controle das regras relacionadas à devolução.
- **Uso de `textContent` no painel da API:** os valores recebidos são inseridos como texto, evitando que conteúdo digitado seja interpretado como HTML.
- **Campos de data:** utilizei `DateField`, pois o controle precisa do dia do empréstimo e da previsão de devolução, sem necessidade de registrar horário.

## Consultas com Django ORM

Utilizei o ORM do Django para consultar e organizar os registros. Entre as operações aplicadas estão:

| Operação | Finalidade |
|---|---|
| `Emprestimo.objects.count()` | Consultar o total de empréstimos |
| `filter(status=valor).count()` | Contar os registros de cada status |
| `filter(status="emprestado", devolucao_prevista__lt=hoje).count()` | Identificar empréstimos em atraso |
| `filter(responsavel__icontains=q)` | Pesquisar pelo nome do responsável |
| `filter(status=status)` | Filtrar pelo status |
| `filter(equipamento_id=...)` | Filtrar por equipamento |
| `order_by("-data_emprestimo", "-id")` | Exibir os registros mais recentes primeiro |
| `select_related("equipamento")` | Buscar os dados do equipamento junto ao empréstimo |

## API

Como parte do projeto, também implementei endpoints para trabalhar com os registros em formato JSON.

| Operação | Método | Rota | Resultado |
|---|---|---|---|
| Listar empréstimos | GET | `/api/emprestimos/` | Retorna os registros em JSON |
| Filtrar por status | GET | `/api/emprestimos/?status=emprestado` | Retorna os registros do status informado |
| Cadastrar empréstimo | POST | `/api/emprestimos/criar/` | Cria o registro ou retorna os erros de validação |

A página `/api/pagina/` consome esses dados utilizando `fetch`.

Para gerar o JSON, implementei a função `serializar()`, que transforma os dados do model em um dicionário com valores que podem ser enviados na resposta. As datas são convertidas para o formato ISO.

No cadastro pela API, mantive a proteção CSRF do Django. A página envia o token no cabeçalho `X-CSRFToken`, e a view aceita apenas requisições POST.

## Como executar o projeto

### Requisitos

- Python 3.12 ou superior;
- pip;
- Acesso ao terminal;
- Dependências listadas em `requirements.txt`.

### Instalação

Clone o repositório e entre na pasta do projeto:

```bash
git clone https://github.com/SamyrFarias/controle-emprestimo-equipamentos.git
cd controle-emprestimo-equipamentos
```

Crie e ative um ambiente virtual:

```bash
python -m venv venv
```

No Windows:

```bash
venv\Scripts\activate
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

Execute as migrations:

```bash
python manage.py migrate
```

Para inserir os dados de demonstração, execute:

```bash
python manage.py popular
```

Por fim, inicie o servidor:

```bash
python manage.py runserver
```

A aplicação ficará disponível em:

- Sistema: `http://127.0.0.1:8000/`
- Página da API: `http://127.0.0.1:8000/api/pagina/`

Para encerrar o servidor, utilize `Ctrl+C` no terminal. Os dados cadastrados ficam armazenados no banco SQLite do projeto.

## Dados de demonstração

O comando `python manage.py popular` cadastra cinco equipamentos e dezoito empréstimos para facilitar a visualização e os testes do sistema. A distribuição prevista é de treze devolvidos, três emprestados — sendo um em atraso — e dois reservados.

O comando não insere novos dados quando o banco já possui registros. Também é possível cadastrar informações diretamente pelas páginas do sistema ou pelo painel administrativo do Django.

## Estrutura do projeto

A organização principal está distribuída da seguinte forma:

```text
manage.py
requirements.txt
config/
    settings.py
    urls.py
emprestimos/
    models.py
    forms.py
    views.py
    urls.py
    admin.py
    management/
        commands/
            popular.py
    migrations/
    templates/
        emprestimos/
    static/
        css/
            estilo.css
```

## Desenvolvimento e participação

Desenvolvi o projeto individualmente. Organizei o trabalho em etapas para construir primeiro a estrutura dos dados e, depois, as funcionalidades utilizadas no sistema.

A sequência de desenvolvimento foi:

1. Criação dos models `Equipamento` e `Emprestimo` e configuração das migrations;
2. Desenvolvimento dos formulários, das views e das páginas de cadastro e consulta;
3. Implementação das regras de negócio, validações, indicadores, busca e filtros;
4. Criação do comando para inserir dados de demonstração;
5. Implementação dos endpoints JSON e da página que consome a API;
6. Organização da documentação do projeto.

As etapas acima descrevem a organização do desenvolvimento. O histórico de commits e branches do Git deve ser consultado separadamente para confirmar como as alterações foram registradas no repositório.

## Dificuldades encontradas

Durante a execução do projeto no VS Code, tive um problema em que o terminal não reconhecia o comando `python`. Isso acontecia porque o Python não estava instalado corretamente no ambiente, e o Windows direcionava o comando para a Microsoft Store.

Resolvi a situação instalando o Python e marcando a opção **Add python.exe to PATH** durante a instalação. Depois, reabri o VS Code para que o terminal reconhecesse o comando.

## Limitações e melhorias futuras

O sistema atende às funcionalidades propostas, mas ainda existem pontos que podem ser desenvolvidos em versões futuras:

- Adicionar autenticação e níveis de acesso;
- Permitir editar e excluir equipamentos;
- Criar um histórico das alterações de status;
- Implementar paginação na listagem;
- Desenvolver testes automatizados;
- Ampliar a API para permitir edição e exclusão;
- Criar notificações para empréstimos próximos do prazo ou em atraso.

Essas melhorias podem tornar o controle mais completo e adequado ao uso em um laboratório ou almoxarifado.

## Uso de IA

Durante o desenvolvimento do projeto, utilizei o Claude (Anthropic) como ferramenta de apoio.

| Data | Ferramenta | Finalidade | Onde foi utilizado |

| 07/12/2026 | Claude | Sugestões de melhorias de layout e usabilidade da listagem de empréstimos. | `base.html`, templates de listagem e `static/css/estilo.css` |
| 07/12/2026 | Claude | Apoio na organização do painel inicial e dos indicadores. | Página inicial e painel da API (`/api/pagina/`) |
| 08/12/2026 | Claude | Revisão do projeto antes da entrega. | README, estrutura de arquivos e configuração do projeto |

A ferramenta foi utilizada como apoio durante o desenvolvimento e a revisão. A implementação e a validação do funcionamento devem ser compreendidas a partir do código e dos testes realizados.
