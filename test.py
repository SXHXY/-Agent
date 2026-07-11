from modelscope import snapshot_download
from sentence_transformers import SentenceTransformer


# 下载模型
model_path = snapshot_download(
    "AI-ModelScope/bge-small-zh-v1.5"
)


print("模型路径:")
print(model_path)


# 加载模型
model = SentenceTransformer(
    model_path
)


text = "会员专享券ROI最高"

vector = model.encode(text)


print("向量长度:")
print(len(vector))

print(vector[:5])