import os
import requests
from dotenv import load_dotenv

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_BOOKS_API_KEY")


def buscar_livro_por_titulo(titulo, max_results=5):
    """Busca um livro específico na Google Books API pelo título.
    Extrai e limpa os dados, incluindo a categoria principal do livro.
    """
    url = f"https://www.googleapis.com/books/v1/volumes?q=intitle:{titulo}&maxResults={max_results}&key={GOOGLE_API_KEY}"

    response = requests.get(url)
    if response.status_code != 200:
        print(
            f"Erro ao acessar API ({response.status_code}) na busca por título."
        )
        return []

    items = response.json().get("items", [])
    livros = []

    for item in items:
        info = item.get("volumeInfo", {})
        description = info.get("description", "")
        categories = info.get("categories", ["fiction"])

        # Garante apenas livros com descrição válida para vetorização
        if description and len(description.split()) >= 15:
            # Extrai a primeira categoria ou define "fiction" como padrão
            categoria_principal = categories[0] if categories else "fiction"

            livros.append(
                {
                    "id": item.get("id"),
                    "title": info.get("title", "Sem título"),
                    "authors": ", ".join(
                        info.get("authors", ["Autor desconhecido"])
                    ),
                    "categories": categories,
                    "categoria_principal": categoria_principal,
                    "description": description,
                    "thumbnail": info.get("imageLinks", {}).get(
                        "thumbnail", ""
                    ),
                }
            )

    return livros


def buscar_candidatos_por_categoria(categoria, max_results=40):
    """Busca uma lista de livros candidatos dentro de uma determinada categoria na Google API."""
    url = f"https://www.googleapis.com/books/v1/volumes?q=subject:{categoria}&maxResults={max_results}&key={GOOGLE_API_KEY}"

    response = requests.get(url)
    if response.status_code != 200:
        print(f"Erro ao buscar candidatos para categoria '{categoria}'")
        return []

    items = response.json().get("items", [])
    candidatos = []

    for item in items:
        info = item.get("volumeInfo", {})
        description = info.get("description", "")

        # Filtra descrições muito curtas
        if description and len(description.split()) >= 20:
            categories = info.get("categories", ["Geral"])
            candidatos.append(
                {
                    "id": item.get("id"),
                    "title": info.get("title", "Sem título"),
                    "authors": ", ".join(
                        info.get("authors", ["Autor desconhecido"])
                    ),
                    "categories": ", ".join(categories),
                    "description": description,
                    "thumbnail": info.get("imageLinks", {}).get(
                        "thumbnail", ""
                    ),
                }
            )

    return candidatos