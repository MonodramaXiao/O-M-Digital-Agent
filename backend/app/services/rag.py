"""RAG 服务：向量检索 + Ollama LLM 生成回答"""
import httpx
from typing import Optional
from langchain_chroma import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from app.config import settings

_vectorstore: Optional[Chroma] = None
_embeddings = None


def _get_embeddings():
    global _embeddings
    if _embeddings is None:
        _embeddings = HuggingFaceEmbeddings(
            model_name=settings.EMBED_MODEL,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )
    return _embeddings


def get_vectorstore() -> Chroma:
    global _vectorstore
    if _vectorstore is None:
        _vectorstore = Chroma(
            collection_name="ops_kb",
            embedding_function=_get_embeddings(),
            persist_directory=settings.CHROMA_PERSIST_DIR,
        )
    return _vectorstore


def add_kb_entry(entry_id: int, question: str, answer: str, category: str = "通用"):
    """将知识库条目添加到向量库"""
    vs = get_vectorstore()
    doc_id = f"kb_{entry_id}"
    vs.add_texts(
        texts=[f"问题：{question}\n答案：{answer}"],
        metadatas=[{"entry_id": entry_id, "category": category}],
        ids=[doc_id],
    )


def delete_kb_entry(entry_id: int):
    vs = get_vectorstore()
    vs.delete(ids=[f"kb_{entry_id}"])


def retrieve_context(query: str, k: int = 3) -> str:
    vs = get_vectorstore()
    results = vs.similarity_search(query, k=k)
    if not results:
        return ""
    return "\n\n".join(doc.page_content for doc in results)


def chat_with_ollama(user_query: str, context: str) -> str:
    """调用本地 Ollama 模型生成回答"""
    system_prompt = (
        "你是一名企业内部运维智能助手。请根据提供的知识库内容回答用户问题，"
        "回答要简洁、准确、有条理。如果知识库中没有相关信息，请如实告知用户，"
        "并建议提交在线工单由人工处理。禁止编造不存在的信息。"
    )
    if context:
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"【参考知识库】\n{context}\n\n【用户问题】\n{user_query}"},
        ]
    else:
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_query},
        ]

    try:
        with httpx.Client(timeout=90) as client:
            resp = client.post(
                f"{settings.OLLAMA_BASE_URL}/api/chat",
                json={"model": settings.OLLAMA_MODEL, "messages": messages, "stream": False},
            )
            resp.raise_for_status()
            data = resp.json()
            return data["message"]["content"]
    except Exception as e:
        return f"[AI 服务暂时不可用，请提交工单由人工处理。错误：{e}]"


def ask(user_query: str) -> dict:
    context = retrieve_context(user_query)
    answer = chat_with_ollama(user_query, context)
    return {"answer": answer, "has_context": bool(context)}
