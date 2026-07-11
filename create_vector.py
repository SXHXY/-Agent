from langchain_community.vectorstores import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_huggingface import HuggingFaceEmbeddings


# =========================
# 1. 加载Embedding模型
# =========================

embeddings = HuggingFaceEmbeddings(
    model_name=r"C:\Users\李雅婷\.cache\modelscope\models\AI-ModelScope--bge-small-zh-v1.5\snapshots\master"
)


# =========================
# 2. 加载knowledge所有txt
# =========================

loader = DirectoryLoader(
    "./knowledge",
    glob="*.txt",
    loader_cls=TextLoader,
    loader_kwargs={
        "encoding": "utf-8"
    }
)

documents = loader.load()


print("知识库文件数量:")
print(len(documents))


# =========================
# 3. 文本切片
# =========================

splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)


docs = splitter.split_documents(documents)


print("切片数量:")
print(len(docs))


# =========================
# 4. 创建Chroma向量库
# =========================

db = Chroma.from_documents(
    documents=docs,
    embedding=embeddings,
    persist_directory="./chroma_db"
)


print("======向量库创建完成======")