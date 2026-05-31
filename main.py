from typing import Optional
from fastapi import FastAPI, HTTPException, status, Query
from models import Livro, LivroCriar, LivroAtualizar
from repository import RepositorioEmMemoria, RepositorioLivros

class ServicoLivros:
    def __init__(self, repositorio: RepositorioLivros) -> None:
        self._repo = repositorio
    def listar(self, titulo: Optional[str] = None, autor: Optional[str] = None) -> list[Livro]:
        return self._repo.listar(titulo=titulo, autor=autor)
    def buscar(self, livro_id: int) -> Livro | None:
        return self._repo.buscar_por_id(livro_id)
    def criar(self, dados: LivroCriar) -> Livro:
        return self._repo.adicionar(dados)
    def atualizar(self, livro_id: int, dados: LivroAtualizar) -> Livro | None:
        return self._repo.atualizar(livro_id, dados)
    def remover(self, livro_id: int) -> bool:
        return self._repo.remover(livro_id)

app = FastAPI(title="Catálogo de Livros", version="1.0.0")
servico = ServicoLivros(RepositorioEmMemoria())

@app.get("/livros", response_model=list[Livro])
def listar_livros(
    titulo: Optional[str] = Query(None, description="Filtrar livros contendo este título parcial"),
    autor: Optional[str] = Query(None, description="Filtrar livros contendo este autor parcial"),
    pagina: int = Query(1, ge=1, description="Numero da pagina"),
    tamanho: int = Query(10, ge=1, le=100, description="Quantidade de itens por pagina"),
):
    livros = servico.listar(titulo=titulo, autor=autor)
    inicio = (pagina - 1) * tamanho
    fim = inicio + tamanho
    return livros[inicio:fim]

@app.get("/livros/{livro_id}", response_model=Livro)
def buscar_livro(livro_id: int):
    livro = servico.buscar(livro_id)
    if livro is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Livro nao encontrado")
    return livro

@app.post("/livros", response_model=Livro, status_code=status.HTTP_201_CREATED)
def criar_livro(dados: LivroCriar):
    return servico.criar(dados)

@app.put("/livros/{livro_id}", response_model=Livro)
def atualizar_livro(livro_id: int, dados: LivroAtualizar):
    livro = servico.atualizar(livro_id, dados)
    if livro is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Livro nao encontrado")
    return livro

@app.delete("/livros/{livro_id}", status_code=status.HTTP_200_OK)
def remover_livro(livro_id: int):
    if not servico.remover(livro_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Livro nao encontrado")
    return {"mensagem": "Livro removido com sucesso"}