import os

from dotenv import load_dotenv
from urllib.parse import quote_plus
from sqlalchemy import create_engine


load_dotenv()


USER = os.getenv("MYSQL_USER")

PASSWORD = quote_plus(
    os.getenv("MYSQL_PASSWORD")
)

HOST = os.getenv("MYSQL_HOST")

PORT = os.getenv("MYSQL_PORT")

DATABASE = os.getenv("MYSQL_DATABASE")


engine = create_engine(
    f"mysql+pymysql://{USER}:{PASSWORD}@{HOST}:{PORT}/{DATABASE}"
)


# 测试连接
try:
    with engine.connect() as conn:
        print("数据库连接成功！")

except Exception as e:
    print("数据库连接失败")
    print(e)