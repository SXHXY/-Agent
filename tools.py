from rag_tool import knowledge_search_tool
from recommendation import generate_recommendation
from analysis_show import (
    total_sales,
    total_orders,
    promotion_sales,
    promotion_roi,
    get_channel_analysis
)


def sales_tool():

    """
    查询总销售额
    """

    result = total_sales()

    return result.to_dict(
        orient="records"
    )



def promotion_tool():

    """
    查询促销活动销售情况
    """

    result = promotion_sales()

    return result.to_dict(
        orient="records"
    )



def roi_tool():

    """
    查询活动ROI排名
    """

    result = promotion_roi()

    return result.to_dict(
        orient="records"
    )



def channel_tool():

    """
    查询渠道销售效果
    """

    result = get_channel_analysis()

    return result.to_dict(
        orient="records"
    )

def recommendation_tool():
    """
       根据促销活动数据、ROI和渠道效果，
       自动生成营销优化建议。
     """

    roi = promotion_roi()

    promotion = promotion_sales()

    channel = get_channel_analysis()

    result = generate_recommendation(
        roi.to_dict("records"),
        promotion.to_dict("records"),
        channel.to_dict("records")
    )


    return result

def knowledge_tool(query: str):
    """
    查询电商营销知识库。
    """
    return knowledge_search_tool(query)

if __name__=="__main__":

    print("销售:")
    print(sales_tool())


    print("\n活动ROI:")
    print(roi_tool())


    print("\n策略建议:")
    print(
        recommendation_tool()
    )