## 电商促销活动智能分析 Agent 
 基于 LangChain + DeepSeek + RAG + MySQL 构建的电商营销智能分析 Agent。
## 项目简介
本项目模拟真实企业营销分析场景，通过 AI Agent 自动完成销售数据分析、促销活动评估、ROI 排名、渠道分析及营销策略推荐。

结合 RAG（Retrieval-Augmented Generation） 技术，使 Agent 可以查询营销知识库，在分析业务数据的同时结合运营经验生成更加专业的优化建议。
## 项目演示
1.前端界面展示

<img width="696" height="606" alt="1bd977fbf22c899c37779be419831af" src="https://github.com/user-attachments/assets/8a8f1628-1342-4d5a-8e0c-de49ce5b6771" />

2.数据库查询结果

<img width="491" height="345" alt="29538e338e0337d4bc0a48b6597be50" src="https://github.com/user-attachments/assets/cb43e310-c2e0-4632-9b26-12bee2c51ad6" />

3.知识库回答。

<img width="488" height="464" alt="bfca5842e09688ee7d90f70f1e8c037" src="https://github.com/user-attachments/assets/95ec24bb-eebd-487e-906e-201ff1634072" />

4.Agent自动调用多个工具。

<img width="479" height="461" alt="48caefd5dbe53f1ba21e5155ff89170" src="https://github.com/user-attachments/assets/255bc997-8fd2-40d7-b32b-d4e2d14fb287" />

<img width="414" height="434" alt="960be107b15931c150344be36379cfb" src="https://github.com/user-attachments/assets/82699f56-26bc-4124-af43-2f99546d761b" />

<img width="466" height="452" alt="e5a1f6992cefb78d3a4ca5597a66b6b" src="https://github.com/user-attachments/assets/38de6f55-a749-421d-a7ad-cfdc59af9fc1" />

<img width="446" height="216" alt="49f3b65d1a016262df4b659b0fe9294" src="https://github.com/user-attachments/assets/62a93902-f484-4b56-b4c5-0e4d667f4d01" />

## 功能

总销售额分析

活动销售分析

ROI 排名分析

渠道效果分析

AI 自动生成营销建议

RAG 营销知识检索

## 技术栈

| 模块        | 技术                  |
| --------- | ------------------- |
| LLM       | DeepSeek Chat       |
| Agent     | LangChain           |
| Embedding | BGE-small-zh-v1.5   |
| 向量数据库     | Chroma              |
| 数据分析      | Pandas              |
| 数据库       | MySQL               |
| 前端        | Streamlit           |
| RAG       | LangChain Retriever |
