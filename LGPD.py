from sqlalchemy import create_engine, MetaData, Table, Column, Integer, String, Date, DateTime, insert, text
from datetime import datetime # trabalha com datas e horas
import csv
import time #mede o tempo de execução
import logging #cria logs(registros) de execução do programa
from functools import wraps #Esse aqui preservas as informações de funções quando usa os decorators

#Parte de confuguração de logs
logging.basicConfig(
    level=logging.INFO, #Essa linha define o nível minimo de log ou seja tem INFO,WARNING,ERROR E CRITICAL mas não DEBUG
    format='%(asctime)s - %(levelname)s - %(message)s',  # Aqui é a definição de como a mensagem do log vai aparecer
    #👇  São os destinos que os logs serão enviados
    handlers=[
        logging.FileHandler('execucao.log', encoding='utf-8'),  #O filehandler salva em arquivo abrindo o arquivo execucao.log e escrevendos os logs nele// o 'encoding' permite acentos tipo: ç,á,ã
        logging.StreamHandler()  # Mostra os logs no terminal enquanto o programa roda
    ]
)
         ##👇 Aqui ele cria um objeto logger específico para seu módulo
logger = logging.getLogger(__name__) # o __name__ é o nome do módulo

#  --DECORATOR COM LOGS-- 
def medir_tempo(func):
    """Decorator que mede o tempo de execução de uma função."""
    #Garante que a função original mantenha seu nome e documentação
    @wraps(func)
    # o *args e **kwargs permite que passe um múmero não especificado de argumentos para uma função
    def wrapper(*args, **kwargs):
        inicio = time.perf_counter()  # tempo inicial registra o exato momento antes da função executar (mais preciso que time.time)
        logger.info(f"🚀 Iniciando execução: {func.__name__}") #Aqui é ele registra no log que a função começou

        resultado = func(*args, **kwargs)
        fim = time.perf_counter()     # tempo final
        duracao = fim - inicio

        mensagem = f"⏱ Função '{func.__name__}' executada em {duracao:.6f} segundos."
        logger.info(mensagem)
        print(f"\n{mensagem}\n")

        return resultado
    return wrapper

# O engine ou create_engine serve para conectar o código python ao banco de dados
# 👇 
engine = create_engine("postgresql+psycopg2://alunos:AlunoFatec@174.138.65.214:5432/atividade2", echo=False)
metadata = MetaData()  # Metadata basicamente guarda as informações sobre as tabelas
# o Metadata é tipo um "Catálogo" de tabelas do Schema
           #👇  ele ta criando/representa uma tabela no banco
usuarios = Table(
    'usuarios', metadata,
    Column('id', Integer, primary_key=True), #O Column é a coluna da tabela, define cada campo da tabela
    Column('nome', String(50), nullable=False, index=True),  # nullable= Campo obrigatório / index = true cria um indice no banco o que acelera sua busca
    Column('cpf', String(14), nullable=False),
    Column('email', String(100), nullable=False, unique=True),
    Column('telefone', String(20), nullable=False),
    Column('data_nascimento', Date, nullable=False),
    Column('created_on', DateTime(), default=datetime.now), # Ele ta usando da biblioteca date time e o .now pegas a data e horario do exato momento de execução
    Column('updated_on', DateTime(), default=datetime.now, onupdate=datetime.now)
)

def mascarar_cpf(cpf):
    return f"{cpf[0:3]}.***.***-**"

def nome_mascarado(nome):
    if len(nome) <= 1:
        return nome
    
    palavras = nome.split()

    # essa função é se somente tem uma nome sem sobrenome
    if len(palavras) == 1:
        zero = palavras[0]
        if len(zero) <= 1:
            return zero
        primeiro = zero[0]
        resto = "*" * (len(zero) - 1)
        return f"{primeiro}{resto}"
    
    primeiro_nome = palavras[0]
    sobrenomes = palavras[1:]  

    if len(primeiro_nome) <= 1:
        primeiro_anonimo = primeiro_nome
    else:
        primeiro = primeiro_nome[0]
        resto = "*" * (len(primeiro_nome) - 1)
        primeiro_anonimo = f"{primeiro}{resto}"

    return f"{primeiro_anonimo} {' '.join(sobrenomes)}"  

def mascarar_email(email):
    partes = email.split("@")  # dicide o email a partir do @

    if len(partes) != 2:
        return email
    
    usuario = partes[0]
    dominio = partes[1]

    if len(usuario) <= 1:
        return email
    
    primeira_letra = usuario[0]
    resto = "*" * (len(usuario) - 1)

    return f"{primeira_letra}{resto}@{dominio}"

def telefone_ultimos(telefone):
    numero = telefone[-4:]
    return f"{numero}"

metadata.create_all(engine)
# Cria todas as tabelas definidas no metadata no banco de dados
# Se a tabela já existir, não faz nada (não dá erro)
# Equivalente a executar CREATE TABLE IF NOT EXISTS ...

# --FUNÇÃO COM DECORATOR-- 
@medir_tempo
def gerar_arquivos_por_ano():
    """Gera arquivos CSV por ano de nascimento com dados anonimizados"""
    logger.info("Iniciando geração de arquivos por ano")

    print("=" * 60)
    print("GERANDO ARQUIVOS CSV POR ANO (DADOS ANONIMIZADOS)")
    print("=" * 60)
    
    total_geral = 0
    
    for ano in range(1991, 1995):
        with engine.connect() as conn:
            result = conn.execute(text(f"""
                SELECT * FROM usuarios
                WHERE EXTRACT(YEAR FROM data_nascimento)={ano}                      
            """))
        
        # 👇Esse aqui é o nome do arquico csv    
        nome_arquivo = f"nascidos_{ano}.csv"
        # Aqui é onde cria dde fato o arquivo CSV
        with open(nome_arquivo, 'w', newline='', encoding='utf-8') as arquivo_csv:  # forma de delimitar como e quais posiçoes vão estar os dados csv
            colunas = ['id', 'nome', 'cpf', 'email', 'telefone', 'data_nascimento']
            writer = csv.DictWriter(arquivo_csv, fieldnames=colunas)

            writer.writeheader()

            contador = 0
            for row in result:
                writer.writerow({
                    "id": row.id,
                    'nome': nome_mascarado(row.nome),
                    'cpf': mascarar_cpf(row.cpf),
                    'email': mascarar_email(row.email),
                    'telefone': telefone_ultimos(row.telefone),
                    'data_nascimento': row.data_nascimento
                })
                contador += 1
            
            total_geral += contador
            
            mensagem = f"✅ {nome_arquivo:25} | {contador:3} registros (anonimizados)"
            print(mensagem)
            logger.info(mensagem)
    
    logger.info(f"Total de registros processados por ano: {total_geral}")
    print("=" * 60)
    
    return total_geral

@medir_tempo
def gerar_arquivo_todos():
    """Gera arquivo CSV com todos os usuários sem anonimização"""
    logger.info("Iniciando geração de arquivo com todos os registros")
    
    print("\nGERANDO ARQUIVO ÚNICO COM TODOS OS REGISTROS")
    print("=" * 60)
    
    with engine.connect() as conn:
        result = conn.execute(text("SELECT * FROM usuarios"))

        with open('todos.csv', 'w', newline='', encoding='utf-8') as arquivo_csv:
            colunas = ['nome', 'cpf']
            writer = csv.DictWriter(arquivo_csv, fieldnames=colunas)

            writer.writeheader()

            total = 0
            for row in result:
                writer.writerow({
                    'nome': row.nome,
                    'cpf': row.cpf
                })
                total += 1
        
        mensagem = f"✅ todos.csv criado com {total} registros (DADOS ORIGINAIS)" 
        print(mensagem)
        logger.info(mensagem)
    
    print("=" * 60)
    
    return total

if __name__ == "__main__":
    logger.info("=" * 80)
    logger.info("INICIANDO PROCESSAMENTO DE DADOS")
    logger.info("=" * 80)
    
    # Gerar arquivos por ano (com medição de tempo)
    total_por_ano = gerar_arquivos_por_ano()
    
    # Gerar arquivo com todos (com medição de tempo)
    total_todos = gerar_arquivo_todos()
    
    # Exibir amostra
    print("\nAMOSTRA DE USUÁRIOS CADASTRADOS:")
    print("=" * 60)
    
    users = []
    with engine.connect() as conn:
        result = conn.execute(text("SELECT * FROM usuarios LIMIT 5;"))
        # result=  conn.execute(text("SELECT * FROM usuarios"))

        for row in result:
            cpf_mascarado = mascarar_cpf(row.cpf)
            nome_protegido = nome_mascarado(row.nome)
            email_protegido = mascarar_email(row.email)
            numero_anonimo = telefone_ultimos(row.telefone)
            
            print(f"\nid: {row.id}")
            print(f"nome: {nome_protegido}")
            print(f"Email: {email_protegido}")
            print(f"telefone: {numero_anonimo}")
            print(f"cpf: {cpf_mascarado}")
            print("-" * 60)
    
    # Log final
    logger.info("=" * 80)
    logger.info("PROCESSAMENTO CONCLUÍDO COM SUCESSO")
    logger.info(f"Total processado (por ano): {total_por_ano} registros")
    logger.info(f"Total processado (arquivo completo): {total_todos} registros")
    logger.info("=" * 80)
    
    print("\n PROCESSO CONCLUÍDO!")
    print(" Logs salvos em: execucao.log")