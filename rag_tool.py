from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings


# 加载embedding模型

embeddings = HuggingFaceEmbeddings(
    model_name=r"C:\Users\李雅婷\.cache\modelscope\models\AI-ModelScope--bge-small-zh-v1.5\snapshots\master"
)



# 加载向量数据库

db = Chroma(
    persist_directory="./chroma_db",
    embedding_function=embeddings
)



def knowledge_search_tool(query:str):
    """
    根据营销知识库回答电商运营策略问题。
    """

    docs = db.similarity_search(
        query,
        k=3
    )


    result = []

    for doc in docs:
        result.append(
            doc.page_content
        )


    return "\n\n".join(result)