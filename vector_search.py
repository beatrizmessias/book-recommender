import numpy as np
from data_exploration import (
    buscar_candidatos_por_categoria,
    buscar_livro_por_titulo,
)
from langchain_huggingface import HuggingFaceEmbeddings

print("Carregando modelo de embeddings local...")
embeddings_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
)

def recomendar_livros_similares(titulo_livro_usuario, top_k=3):
    """Dado o título do livro digitado, identifica a categoria automaticamente, busca candidatos na Google API e reordena por similaridade vetorial.
    """
    # 1. Busca o livro de origem digitado pelo usuário
    livros_encontrados = buscar_livro_por_titulo(titulo_livro_usuario)

    if not livros_encontrados:
        print(f"Livro '{titulo_livro_usuario}' não foi encontrado.")
        return [], None

    livro_alvo = livros_encontrados[0]

    # 2. Extrai a categoria da API
    categoria_detectada = livro_alvo["categoria_principal"]

    print(
        f"\nLivro selecionado: '{livro_alvo['title']}' por {livro_alvo['authors']}"
    )
    print(f"Categoria detectada automaticamente: '{categoria_detectada}'")

    # 3. Gera o vetor da descrição do livro de origem
    vetor_alvo = embeddings_model.embed_query(livro_alvo["description"])

    # 4. Busca candidatos usando a categoria
    candidatos = buscar_candidatos_por_categoria(
        categoria_detectada, max_results=40
    )

    # Fallback: Se a categoria específica não retornar candidatos, tenta "fiction"
    if not candidatos and categoria_detectada.lower() != "fiction":
        print(
            "Nenhum candidato na categoria original. Tentando busca geral em 'fiction'..."
        )
        candidatos = buscar_candidatos_por_categoria("fiction", max_results=40)

    if not candidatos:
        return [], livro_alvo

    # 5. Remove o próprio livro de origem da lista de candidatos
    candidatos = [c for c in candidatos if c["id"] != livro_alvo["id"]]

    # 6. Vetoriza todas as descrições dos candidatos
    descricoes_candidatos = [c["description"] for c in candidatos]
    vetores_candidatos = embeddings_model.embed_documents(
        descricoes_candidatos
    )

    # 7. Calcula a Similaridade de Cosseno
    pontuacoes = []
    for i, v_cand in enumerate(vetores_candidatos):
        sim = np.dot(vetor_alvo, v_cand) / (
            np.linalg.norm(vetor_alvo) * np.linalg.norm(v_cand)
        )
        pontuacoes.append((sim, candidatos[i]))

    # 8. Ordena pela maior similaridade
    pontuacoes.sort(key=lambda x: x[0], reverse=True)

    return pontuacoes[:top_k], livro_alvo

if __name__ == "__main__":
    termo = "Dom Casmurro"

    # Captura tanto as recomendações quanto o livro base que a função retorna
    recomendacoes, livro_base = recomendar_livros_similares(
        titulo_livro_usuario=termo, top_k=3
    )

    if livro_base:
        print(
            f"\nLivro Selecionado: '{livro_base['title']}' por {livro_base['authors']}"
        )
        print(
            f"Categoria Detectada: '{livro_base['categoria_principal']}'\n"
        )

        print(f"--- RECOMENDAÇÕES PARA QUEM GOSTOU DE '{termo}' ---")
        for score, livro in recomendacoes:
            print(f"\n[Similaridade Semântica: {score:.2f}]")
            print(f"Título: {livro['title']}")
            print(f"Autor(es): {livro['authors']}")
            print(f"Trecho: {livro['description'][:140]}...")
    else:
        print(f"O livro '{termo}' não foi encontrado.")