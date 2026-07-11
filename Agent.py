import os

from dotenv import load_dotenv
from langchain_core.messages import SystemMessage
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from memory import memory

from tools import (
    sales_tool,
    roi_tool,
    promotion_tool,
    channel_tool,
    recommendation_tool,
    knowledge_tool
)


load_dotenv()


api_key = os.getenv(
    "DEEPSEEK_API_KEY"
)



llm = ChatOpenAI(
    model="deepseek-chat",
    api_key=api_key,
    base_url="https://api.deepseek.com",
    temperature=0
)



tools=[

    sales_tool,
    roi_tool,
    promotion_tool,
    channel_tool,
    recommendation_tool,
    knowledge_tool

]


agent = create_agent(
    model=llm,
    tools=tools,
    checkpointer=memory
)
while True:

    question = input("\n请输入问题：")

    if question == "退出":
        break

    result = agent.invoke(
        {
            "messages": [
                SystemMessage(
                    content="""
你是一名专业的电商营销分析Agent。

你的职责：

1. 查询销售数据时使用 sales_tool
2. 查询ROI时使用 roi_tool
3. 查询促销活动时使用 promotion_tool
4. 查询渠道效果时使用 channel_tool
5. 制定营销方案时使用 recommendation_tool
6. 遇到营销知识、运营经验、促销规则等问题时，使用 knowledge_tool 查询知识库。
7. 如果数据库和知识库都需要，请先查询数据库，再查询知识库，最后综合回答。
"""
                ),
                HumanMessage(content=question)
            ]
        },
        config={
            "configurable": {
                "thread_id": "user001"
            }
        }
    )

    print("\nAI回答：")
    print(result["messages"][-1].content)