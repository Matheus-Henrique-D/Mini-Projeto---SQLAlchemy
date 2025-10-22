# Segundo Mini Projeto - Lei Geral de Proteção de Dados (LGPD)

[cite_start]Este repositório contém a resolução do Segundo Mini Projeto da Fatec Rio Claro, focado no tema da Lei Geral de Proteção de Dados (LGPD)[cite: 4].

[cite_start]O objetivo do projeto é desenvolver um script em Python que se conecta a um banco de dados PostgreSQL, processa dados pessoais de usuários e gera relatórios em CSV, aplicando regras de anonimização de dados [cite: 39] [cite_start]e medindo a performance da execução [cite: 56][cite_start], tudo em conformidade com os princípios da LGPD[cite: 6].

## Atividades Realizadas

O script implementa as quatro atividades principais descritas no documento do projeto:

### 1. Anonimização de Dados (Atividade 1)
[cite_start]Foram criadas funções para mascarar dados pessoais sensíveis, conforme solicitado[cite: 39]:
* **Nome:** Mantém a primeira letra do primeiro nome e o(s) sobrenome(s), substituindo o restante do primeiro nome por asteriscos (`*`). (Ex: `Olivia Araújo` -> `O***** Araújo`) [cite_start][cite: 40, 42]
* **CPF:** Mantém os três primeiros e os dois últimos dígitos, substituindo o meio por asteriscos. (Ex: `237.615.809-59` -> `237.***.***-**`) [cite_start][cite: 43, 47]
* **E-mail:** Mantém a primeira letra do usuário e todo o domínio, substituindo o restante do usuário por asteriscos. (Ex: `nuneserick@example.com` -> `n*********@example.com`) [cite_start][cite: 44, 48]
* **Telefone:** Exibe apenas os últimos 4 dígitos do número. (Ex: `+55 (011) [cite_start]9483-6810` -> `6810`) [cite: 45, 49]

### 2. Relatórios Anuais Anonimizados (Atividade 2)
[cite_start]O script gera arquivos `.csv` separados para cada ano de nascimento [cite: 50] (especificamente para os anos de 1991 a 1994, conforme o loop no código). [cite_start]Esses arquivos contêm os dados dos usuários **anonimizados**[cite: 51].

* **Saída:** `nascidos_1991.csv`, `nascidos_1992.csv`, etc.

### 3. Relatório Geral (Atividade 3)
[cite_start]É gerado um único arquivo `.csv` chamado `todos.csv`[cite: 54]. [cite_start]Este arquivo contém **apenas o nome e o CPF** de todos os usuários [cite: 54][cite_start], e, conforme a especificação, esses dados **não são anonimizados**[cite: 54].

* **Saída:** `todos.csv`

### 4. Monitoramento e Logs (Atividade 4)
Um *decorator* (`@medir_tempo`) foi implementado para medir o tempo de execução das funções principais (Atividade 2 e Atividade 3). [cite_start]O script também utiliza o módulo `logging` para registrar[cite: 56]:
* O início e o fim de cada atividade.
* O tempo de execução de cada função decorada.
* O número de registros processados em cada arquivo.

* **Saída:** `execucao.log`

## Tecnologias Utilizadas

* **Python 3**
* **SQLAlchemy:** Para a conexão com o banco de dados e definição do schema da tabela.
* **Psycopg2:** Driver PostgreSQL para SQLAlchemy.
* **Módulos Nativos:** `csv`, `logging`, `time`, `datetime`, `functools`.

## Pré-requisitos

* Python 3.x
* Acesso ao banco de dados PostgreSQL especificado.

## Instalação

1.  Clone este repositório:
    ```bash
    git clone https://seu-repositorio-url/projeto-lgpd.git
    cd projeto-lgpd
    ```

2.  (Recomendado) Crie um ambiente virtual:
    ```bash
    python -m venv venv
    source venv/bin/activate  # No Windows: venv\Scripts\activate
    ```

3.  Crie um arquivo `requirements.txt` com o seguinte conteúdo:
    ```
    sqlalchemy
    psycopg2-binary
    ```

4.  Instale as dependências:
    ```bash
    pip install -r requirements.txt
    ```

## Configuração do Banco de Dados

O script está configurado para se conectar diretamente ao banco de dados da atividade. As credenciais estão no próprio código e no PDF:

* [cite_start]**Host:** `174.138.65.214` [cite: 33]
* [cite_start]**Database:** `atividade2` [cite: 34]
* [cite_start]**User:** `alunos` [cite: 33]
* [cite_start]**Password:** `AlunoFatec` [cite: 34]

Nenhuma configuração adicional é necessária, desde que o banco de dados esteja acessível.

## Como Executar

Para executar o script, basta rodar o arquivo Python principal (supondo que você o salvou como `processar.py`):

```bash
python processar.py