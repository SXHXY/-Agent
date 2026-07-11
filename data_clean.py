import pandas as pd
import random
import os


# 1. 创建输出文件夹data
def make_output_dir():
    if not os.path.exists("data"):
        os.makedirs("data")


# 2. 通用日期格式化函数
def format_date(val):
    if pd.isna(val):
        return None
    s = str(val).replace("/", "-").strip()
    try:
        return pd.to_datetime(s).strftime("%Y-%m-%d")
    except Exception:
        return None


# 3. 加载原始CSV并完成全字段衍生（原始文件：Data/淘宝用户行为.csv）
def load_raw_data():
    # 读取原始数据
    df_raw = pd.read_csv("Data/淘宝用户行为.csv", encoding="utf-8-sig")
    # 重命名原始字段对齐项目规范
    df_raw.rename(columns={
        "invoice_no": "order_id",
        "customer_id": "user_id",
        "invoice_date": "order_time"
    }, inplace=True)

    # ---------------------- 步骤1：生成商品维度 goods_info ----------------------
    unique_goods = df_raw[["category", "price"]].drop_duplicates().reset_index(drop=True)
    unique_goods["goods_id"] = unique_goods.index + 1
    unique_goods["goods_name"] = unique_goods.apply(lambda x: f"{x['category']}_{round(x['price'])}元商品", axis=1)

    def gen_cost():
        return round(random.uniform(5, 200), 2)

    unique_goods["cost_price"] = unique_goods.apply(lambda x: gen_cost(), axis=1)

    def gen_stock():
        return random.randint(10, 1000)

    unique_goods["stock_num"] = unique_goods.apply(lambda x: gen_stock(), axis=1)
    df_raw = df_raw.merge(unique_goods, on=["category", "price"], how="left")

    # ---------------------- 步骤2：生成用户维度 user_info ----------------------
    user_distinct = df_raw[["user_id"]].drop_duplicates().reset_index(drop=True)

    def gen_reg_date():
        start = pd.to_datetime("2024-01-01")
        end = pd.to_datetime("2026-07-10")
        delta = end - start
        rand_day = random.randint(0, delta.days)
        return (start + pd.Timedelta(days=rand_day)).strftime("%Y-%m-%d")

    user_distinct["register_date"] = user_distinct.apply(lambda x: gen_reg_date(), axis=1)
    split_date = pd.to_datetime("2026-06-18")
    user_distinct["reg_dt"] = pd.to_datetime(user_distinct["register_date"])
    user_distinct["user_type"] = user_distinct["reg_dt"].apply(lambda d: 1 if d >= split_date else 2)
    user_distinct.drop("reg_dt", axis=1, inplace=True)
    channel_list = ["抖音", "淘宝首页", "小红书", "朋友圈广告","微博"]
    user_distinct["source_channel"] = user_distinct.apply(lambda x: random.choice(channel_list), axis=1)

    def gen_phone():
        prefix = ["130", "131", "132", "135", "138", "159", "188"]
        pre = random.choice(prefix)
        suffix = ''.join(random.choices("0123456789", k=8))
        return pre + suffix

    user_distinct["phone"] = user_distinct.apply(lambda x: gen_phone(), axis=1)
    df_raw = df_raw.merge(user_distinct, on="user_id", how="left")

    # ---------------------- 步骤3：定义活动池 & 匹配promotion_id ----------------------
    promo_pool = [

        {"promotion_id": 0, "promotion_name": "日常无促销", "start_time": "2020-01-01", "end_time": "2099-12-31",
         "discount_rule": "无优惠", "total_budget": 0},
        {"promotion_id": 1, "promotion_name": "618大促", "start_time": "2025-06-01", "end_time": "2025-06-20",
         "discount_rule": "满300减50", "total_budget": 120000},
        {"promotion_id": 2, "promotion_name": "双11满减", "start_time": "2025-11-01", "end_time": "2025-11-11",
         "discount_rule": "满200减30", "total_budget": 100000},
        {"promotion_id": 3, "promotion_name": "新品折扣", "start_time": "2025-03-01", "end_time": "2025-03-30",
         "discount_rule": "8折优惠", "total_budget": 45000},
        {"promotion_id": 4, "promotion_name": "限时秒杀", "start_time": "2026-01-01", "end_time": "2026-01-15",
         "discount_rule": "第二件半价", "total_budget": 68000},
        {"promotion_id": 5, "promotion_name": "会员专享券", "start_time": "2026-05-01", "end_time": "2026-05-31",
         "discount_rule": "无门槛10元券", "total_budget": 72000},
        {"promotion_id": 6, "promotion_name": "年末狂欢大促", "start_time": "2025-12-01", "end_time": "2026-01-31",
         "discount_rule": "满400减80", "total_budget": 180000},
    ]
    df_promo_pool = pd.DataFrame(promo_pool)

    # 根据订单日期匹配活动ID
    def match_promo_id(order_dt):
        if pd.isna(order_dt):
            return 0
        # 订单日期标准化，提取月日字符串 %m-%d
        order_dt_obj = pd.to_datetime(order_dt)
        order_md = order_dt_obj.strftime("%m-%d")

        # 只遍历1~6促销活动
        for item in promo_pool[1:]:
            act_start = pd.to_datetime(item["start_time"])
            act_end = pd.to_datetime(item["end_time"])
            act_s_md = act_start.strftime("%m-%d")
            act_e_md = act_end.strftime("%m-%d")

            # 区分跨月活动（年末12.1~1.31）和普通同月活动
            if act_s_md > act_e_md:
                # 跨月：12月 或 1月 命中
                if order_md >= act_s_md or order_md <= act_e_md:
                    return item["promotion_id"]
            else:
                # 同月：月日在区间内命中
                if act_s_md <= order_md <= act_e_md:
                    return item["promotion_id"]
        # 无匹配返回日常0
        return 0
    df_raw["promotion_id"] = df_raw["order_time"].apply(match_promo_id)

    # ---------------------- 步骤4：订单基础金额（原价） ----------------------
    df_raw["quantity"] = df_raw.apply(lambda x: random.randint(1, 10), axis=1)
    df_raw["original_amount"] = round(df_raw["price"] * df_raw["quantity"], 2)

    # ===================== 核心：按活动规则计算优惠金额 =====================
    def calc_discount_amount(row):
        promo_id = row["promotion_id"]
        ori = row["original_amount"]
        qty = row["quantity"]
        status = row["order_status"] if "order_status" in row else 2

        # 取消订单 / 日常单 / 原价0 优惠全为0
        if pd.isna(promo_id) or status == 3 or ori <= 0 or promo_id == 0:
            return 0.0

        if promo_id == 1:  # 618 满300减50
            discount = (ori // 300) * 50
        elif promo_id == 2:  # 双11 满200减30
            discount = (ori // 300) * 30
        elif promo_id == 3:  # 8折
            discount = ori * 0.2
        elif promo_id == 4:  # 第二件半价
            single_price = ori / qty
            discount = single_price / 2 if qty >= 2 else 0
        elif promo_id == 5:  # 无门槛10元
            discount = 10
        elif promo_id == 6:  # 年末满400减80
            discount = (ori // 400) * 80
        else:
            discount = 0
        return round(discount, 2)
    # 订单状态：1待支付 2已完成 3已取消
    status_arr = [1, 2, 3]
    df_raw["order_status"] = df_raw.apply(lambda x: random.choice(status_arr), axis=1)
    # 计算优惠
    df_raw["discount_amount"] = df_raw.apply(calc_discount_amount, axis=1)
    # 取消订单强制优惠清零
    df_raw.loc[df_raw["order_status"] == 3, "discount_amount"] = 0

    # 实付金额
    def calc_pay(ori, disc, status):
        if status == 3:
            return 0.0
        return round(ori - disc, 2)

    df_raw["pay_amount"] = df_raw.apply(
        lambda r: calc_pay(r["original_amount"], r["discount_amount"], r["order_status"]), axis=1)

    # 优惠力度百分比
    def calc_rate(ori, disc):
        if ori <= 0:
            return "0%"
        rate = round(disc / ori * 100, 2)
        return f"{rate}%"

    df_raw["discount_rate"] = df_raw.apply(lambda r: calc_rate(r["original_amount"], r["discount_amount"]), axis=1)

    # ---------------------- 步骤5：生成独立流量表 ----------------------
    traffic_list = []
    tra_channel = ["抖音", "淘宝首页", "小红书", "微博", "朋友圈广告"]
    for i in range(200):
        log_date = gen_reg_date()
        channel = random.choice(tra_channel)
        expose = random.randint(100, 10000)
        click = random.randint(10, int(expose / 2))
        cost = round(random.uniform(0.01, 500), 2)
        traffic_list.append({
            "log_id": i + 1,
            "log_date": log_date,
            "channel": channel,
            "expose_num": expose,
            "click_num": click,
            "ad_cost": cost
        })
    df_traffic_base = pd.DataFrame(traffic_list)

    # 返回主表、活动池、流量基础表三元组
    return df_raw, df_promo_pool, df_traffic_base


# ---------------------- 分表清洗导出函数 ----------------------
# 用户表
def split_user(df):
    cols = ["user_id", "register_date", "user_type", "source_channel", "phone"]
    df_user = df[cols].drop_duplicates(subset=["user_id"]).dropna(subset=["user_id"])
    return df_user


# 商品表
def split_goods(df):
    cols = ["goods_id", "goods_name", "category", "cost_price", "stock_num"]
    df_goods = df[cols].drop_duplicates(subset=["goods_id"])
    df_goods = df_goods.dropna(subset=["goods_id"])
    df_goods = df_goods[(df_goods["cost_price"] >= 0) & (df_goods["stock_num"] >= 0)]
    return df_goods


# 活动表（传入活动池，删除global）
def split_promotion(df_promo_pool):
    df_pro = df_promo_pool.copy()
    df_pro["start_time"] = df_pro["start_time"].apply(format_date)
    df_pro["end_time"] = df_pro["end_time"].apply(format_date)
    return df_pro


# 订单表（包含quantity字段，匹配你的alter修改）
def split_order(df):
    cols = ["order_id", "user_id", "goods_id", "promotion_id", "order_time",
            "original_amount", "discount_amount", "pay_amount", "order_status", "quantity"]
    df_order = df[cols].copy()
    df_order = df_order[(df_order["original_amount"] >= 0) & (df_order["pay_amount"] >= 0)]
    df_order["order_time"] = df_order["order_time"].apply(format_date)
    num_cols = ["original_amount", "discount_amount", "pay_amount", "quantity", "order_status"]
    for c in num_cols:
        df_order[c] = pd.to_numeric(df_order[c], errors="coerce").fillna(0)
    return df_order


# 流量表（传入流量基础表，删除global）
def split_traffic(df_traffic_base):
    df_tra = df_traffic_base.copy()
    df_tra["log_date"] = df_tra["log_date"].apply(format_date)
    num_cols = ["expose_num", "click_num", "ad_cost"]
    for c in num_cols:
        df_tra[c] = pd.to_numeric(df_tra[c], errors="coerce").fillna(0)
    df_tra = df_tra[(df_tra["expose_num"] >= 0) & (df_tra["click_num"] >= 0) & (df_tra["ad_cost"] >= 0)]
    return df_tra


# ---------------------- 主执行入口 ----------------------
def run_clean():
    make_output_dir()
    # 接收三元组返回值，不再使用global全局变量
    full_df, df_promo_pool, df_traffic_base = load_raw_data()

    df_user_info = split_user(full_df)
    df_goods_info = split_goods(full_df)
    df_promotion_info = split_promotion(df_promo_pool)
    df_order_info = split_order(full_df)
    df_traffic_log = split_traffic(df_traffic_base)

    # 导出CSV
    df_user_info.to_csv("Data/user_info.csv", index=False, encoding="utf-8-sig")
    df_goods_info.to_csv("Data/goods_info.csv", index=False, encoding="utf-8-sig")
    df_promotion_info.to_csv("Data/promotion_info.csv", index=False, encoding="utf-8-sig")
    df_order_info.to_csv("Data/order_info.csv", index=False, encoding="utf-8-sig")
    df_traffic_log.to_csv("Data/traffic_log.csv", index=False, encoding="utf-8-sig")

    print("========== 数据清洗拆分完成 ==========")
    print(f"user_info：{len(df_user_info)} 条")
    print(f"goods_info：{len(df_goods_info)} 条")
    print(f"promotion_info：{len(df_promotion_info)} 条")
    print(f"order_info：{len(df_order_info)} 条")
    print(f"traffic_log：{len(df_traffic_log)} 条")
    print("所有数据表已输出至 ./Data 文件夹")


if __name__ == "__main__":
    run_clean()