def generate_recommendation(
        roi_data,
        promotion_data,
        channel_data
):

    # 找ROI最高活动
    best_roi = max(
        roi_data,
        key=lambda x:x["roi"]
    )


    # 找销售最高活动
    best_sales = max(
        promotion_data,
        key=lambda x:x["sales"]
    )


    # 找最好渠道
    best_channel = max(
        channel_data,
        key=lambda x:x["sales"]
    )


    result = f"""
营销分析报告：

1. 最优促销活动

{best_roi['promotion_name']}

ROI:
{best_roi['roi']}

该活动投入产出比最高，
建议增加预算投入。


2. 销售额最高活动

{best_sales['promotion_name']}

销售额:
{best_sales['sales']}

说明该活动用户购买规模最大，
可以继续扩大活动覆盖。


3. 渠道优化建议

最佳渠道:
{best_channel['source_channel']}

销售额:
{best_channel['sales']}

建议：
优先增加该渠道广告预算，
降低低转化渠道投入。


综合建议：

重点推广：
{best_roi['promotion_name']}

辅助推广：
{best_sales['promotion_name']}

广告重点：
{best_channel['source_channel']}
"""

    return result