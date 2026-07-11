import streamlit as st

from Agent import agent
from analysis_show import (
    total_sales,
    total_orders,
    promotion_roi,
    get_channel_analysis
)
from langchain_core.messages import HumanMessage



st.set_page_config(
    page_title="电商促销分析Agent",
    page_icon="📊"
)



st.title(
    "📊 电商促销活动分析 Agent"
)

# =====================
# 数据概览
# =====================


sales = total_sales()

orders = total_orders()

roi_df = promotion_roi()



col1, col2, col3 = st.columns(3)



with col1:

    st.metric(
        "💰 总销售额",
        f"{sales.iloc[0,0]:,.2f}"
    )



with col2:

    st.metric(
        "📦 总订单数",
        orders.iloc[0,0]
    )



with col3:

    max_roi = roi_df["roi"].max()

    st.metric(
        "🚀 最高ROI",
        max_roi
    )

st.divider()


st.subheader(
    "📈 促销活动ROI排行榜"
)


chart_data = roi_df[
    [
        "promotion_name",
        "roi"
    ]
]


st.bar_chart(
    chart_data.set_index(
        "promotion_name"
    )
)
st.divider()


st.subheader(
    "📢 渠道销售分析"
)


channel_df = get_channel_analysis()


st.bar_chart(
    channel_df.set_index(
        "source_channel"
    )
)
# =====================
# 保存聊天记录
# =====================

if "messages" not in st.session_state:

    st.session_state.messages = []



# =====================
# 显示历史消息
# =====================

for message in st.session_state.messages:


    with st.chat_message(
        message["role"]
    ):

        st.markdown(
            message["content"]
        )



# =====================
# 输入框
# =====================

question = st.chat_input(
    "请输入你的问题..."
)



if question:


    # 显示用户问题

    with st.chat_message("user"):

        st.markdown(question)



    # 保存用户消息

    st.session_state.messages.append(
        {
            "role":"user",
            "content":question
        }
    )



    # 调用Agent

    with st.chat_message("assistant"):


        with st.spinner(
            "AI正在分析数据..."
        ):


            result = agent.invoke(
                {
                    "messages":[
                        HumanMessage(
                            content=question
                        )
                    ]
                },
                config={
                    "configurable": {
                        "thread_id": "user001"
                    }
                }


            )


            answer = result["messages"][-1].content



        st.markdown(answer)



    # 保存AI回答

    st.session_state.messages.append(
        {
            "role":"assistant",
            "content":answer
        }
    )