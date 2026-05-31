"""
Camada de dados (Repository).
O repository isola o mecanismo de persistência de dados das regras de negócio.
"""

from abc import ABC, abstractmethod
from typing import Optional

from models import Livro, LivroCriar, LivroAtualizar


class RepositorioLivros(ABC):
    """Interface que define as operações obrigatórias do repositório."""

    @abstractmethod
    def listar(self, titulo: Optional[str] = None, autor: Optional[str] = None) -> list[Livro]:
        ...

    @abstractmethod
    def buscar_por_id(self, livro_id: int) -> Livro | None:
        ...

    @abstractmethod
    def adicionar(self, dados: LivroCriar) -> Livro:
        ...

    @abstractmethod
    def atualizar(self, livro_id: int, dados: LivroAtualizar) -> Livro | None:
        ...

    @abstractmethod
    def remover(self, livro_id: int) -> bool:
        ...


class RepositorioEmMemoria(RepositorioLivros):
    """
    Implementação em memória que armazena os livros em um dicionário.
    """

    def __init__(self) -> None:
        self._livros: dict[int, Livro] = {}
        self._proximo_id: int = 1

    def listar(self, titulo: Optional[str] = None, autor: Optional[str] = None) -> list[Livro]:
        resultados = list(self._livros.values())
        
        # Busca por trecho do título (case-insensitive)
        if titulo:
            resultados = [l for l in resultados if titulo.lower() in l.titulo.lower()]
            
        # Filtro por trecho do autor (case-insensitive)
        if autor:
            resultados = [l for l in resultados if autor.lower() in l.autor.lower()]
            
        return resultados

    def buscar_por_id(self, livro_id: int) -> Livro | None:
        return self._livros.get(livro_id)

    def adicionar(self, dados: LivroCriar) -> Livro:
        novo = Livro(
            id=self._proximo_id,
            titulo=dados.titulo,
            autor=dados.autor,
            ano=dados.ano,
            isbn=dados.isbn,
        )
        self._livros[novo.id] = novo
        self._proximo_id += 1
        return novo

    def atualizar(self, livro_id: int, dados: LivroAtualizar) -> Livro | None:
        if livro_id not in self._livros:
            return None
        
        atualizado = Livro(
            id=livro_id,
            titulo=dados.titulo,
            autor=dados.autor,
            ano=dados.ano,
            isbn=dados.isbn,
        )
        self._livros[livro_id] = atualizado
        return atualizado

    def remover(self, livro_id: int) -> bool:
        if livro_id not in self._livros:
            return False
        del self._livros[livro_id]
        return True