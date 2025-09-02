import sys
from app.constants import PRODUCT_MAPPING
from app.TasksInterface import TasksInterface

def executar_task(nome: str, ano: int):
    print(f"Executando a task {nome} para o ano {ano}")
    if nome in PRODUCT_MAPPING:
        PRODUCT_MAPPING[nome]().run_workflow(ano)
        print(f"Task reconhecida: {PRODUCT_MAPPING[nome]}")
    else:
        raise ValueError("Task não reconhecida")
        
if __name__ == '__main__':
    try:
        try:
            nome = str(sys.argv[1])
        except IndexError:
            raise IndexError("Nome da task não fornecido")

        try:
            ano = int(sys.argv[2])
        except IndexError:
            raise IndexError("Ano não fornecido")
        except ValueError:
            raise ValueError(f"Ano {sys.argv[2]} inválido")
    except Exception as e:
        print(sys.argv)
        sys.exit(1)
        raise e 
    executar_task(nome, ano)
