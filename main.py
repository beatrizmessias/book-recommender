from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from vector_search import recomendar_livros_similares

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {
        "status": "online",
        "message": "Bem-vindo ao Recomendador Semântico de Livros"
    }

@app.get("/recomendar")
def recomendar(
    titulo: str = Query(
        ...,
        description="Digite o título de um livro que você gostou (ex: '1984')",
    ),
    top_k: int = Query(
        4, ge=1, le=10, description="Quantidade de recomendações retornadas"
    ),
):
    """O usuário digita apenas o nome do livro.
    A API identifica a categoria automaticamente e recomenda livros similares.
    """
    try:
        recomendacoes, livro_alvo = recomendar_livros_similares(
            titulo_livro_usuario=titulo, top_k=top_k
        )

        if not livro_alvo:
            raise HTTPException(
                status_code=404,
                detail=f"O livro '{titulo}' não foi encontrado na base do Google Books.",
            )

        # Formata o resultado em JSON limpo para o Next.js
        resultado = []
        for score, livro in recomendacoes:
            resultado.append(
                {
                    "id": livro["id"],
                    "titulo": livro["title"],
                    "autores": livro["authors"],
                    "categorias": livro["categories"],
                    "descricao": livro["description"],
                    "capa": livro["thumbnail"],
                    "similaridade": round(float(score), 2),
                }
            )

        return {
            "livro_origem": {
                "id": livro_alvo["id"],
                "titulo": livro_alvo["title"],
                "autores": livro_alvo["authors"],
                "categoria_detectada": livro_alvo["categoria_principal"],
                "capa": livro_alvo["thumbnail"],
            },
            "total_recomendacoes": len(resultado),
            "recomendacoes": resultado,
        }

    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Erro interno ao processar busca: {str(e)}"
        )