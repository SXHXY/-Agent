import pandas as pd
from config import engine

# 1. 总销售额
def total_sales():
    sql = """
    SELECT
        SUM(pay_amount) AS total_sales
    FROM order_info
    WHERE order_status = 2;
    """
    return pd.read_sql(sql, engine)
#2.总订单数
def total_orders():
    sql = """
    SELECT COUNT(*) AS total_orders
    FROM order_info
    WHERE order_status = 2;
    """
    return pd.read_sql(sql, engine)
#3.各活动销售额
def promotion_sales():
    sql = """
    SELECT
        p.promotion_name,
        SUM(o.pay_amount) AS sales
    FROM order_info o
    JOIN promotion_info p
    ON o.promotion_id = p.promotion_id
    WHERE o.order_status = 2
    GROUP BY p.promotion_name;
    """
    return pd.read_sql(sql, engine)
#4.商品销量排行
def goods_sales():
    sql = """
    SELECT
        g.goods_name,
        SUM(o.quantity) AS sales_num
    FROM order_info o
    JOIN goods_info g
    ON o.goods_id = g.goods_id
    WHERE o.order_status = 2
    GROUP BY g.goods_name
    ORDER BY sales_num DESC;
    """
    return pd.read_sql(sql, engine)

#5.用户类型消费分析
def user_type_sales():
    sql = """
    SELECT
        u.user_type,
        SUM(o.pay_amount) AS sales
    FROM order_info o
    JOIN user_info u
    ON o.user_id = u.user_id
    WHERE o.order_status = 2
    GROUP BY u.user_type;
    """
    return pd.read_sql(sql, engine)
#6.渠道分析
def get_channel_analysis():

    sql = """
    SELECT
        u.source_channel,
        SUM(o.pay_amount) AS sales
    FROM order_info o
    JOIN user_info u
    ON o.user_id = u.user_id
    WHERE o.order_status = 2
    GROUP BY u.source_channel
    ORDER BY sales DESC;
    """

    return pd.read_sql(sql, engine)

#ROI分析
def get_roi():

    sales_sql = """
    SELECT SUM(pay_amount) AS sales
    FROM order_info
    WHERE order_status = 2;
    """

    cost_sql = """
    SELECT SUM(ad_cost) AS cost
    FROM traffic_log;
    """

    sales = pd.read_sql(sales_sql, engine)["sales"][0]
    cost = pd.read_sql(cost_sql, engine)["cost"][0]

    roi = sales / cost if cost else 0

    return roi

#活动ROI分析
# 活动ROI分析
def promotion_roi():

    sql = """
    SELECT

    p.promotion_name,

    SUM(o.pay_amount) AS revenue,

    SUM(g.cost_price * o.quantity) AS product_cost,

    SUM(o.discount_amount) AS discount_cost,

    p.total_budget

    FROM order_info o

    JOIN goods_info g
    ON o.goods_id = g.goods_id

    JOIN promotion_info p
    ON o.promotion_id = p.promotion_id

    WHERE o.order_status = 2

    GROUP BY 
    p.promotion_name,
    p.total_budget;

    """

    df = pd.read_sql(sql, engine)


    df["profit"] = (
        df["revenue"]
        -
        df["product_cost"]
        -
        df["discount_cost"]
    )

    df["roi"] = df.apply(
        lambda x:
        x["profit"] / x["total_budget"]
        if x["total_budget"] > 0
        else 0,
        axis=1
    )
    df["roi"] = df["roi"].round(2)
    df = df.sort_values(
        by="roi",
        ascending=False
    )
    return df
if __name__ == "__main__":

    print("=====总销售额=====")
    print(total_sales())

    print("=====订单数量=====")
    print(total_orders())

    print("=====活动销售=====")
    print(promotion_sales())

    print("=====商品销量=====")
    print(goods_sales())

    print("=====用户消费=====")
    print(user_type_sales())

    print("=====渠道分析=====")
    print(get_channel_analysis())

    print("=====ROI=====")
    print(get_roi())
    print("=====活动ROI=====")
    print(promotion_roi())