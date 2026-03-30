import akshare as ak
from datetime import datetime, timezone, timedelta
from vnpy.trader.object import BarData
from vnpy.trader.constant import Exchange, Interval
from vnpy.trader.database import get_database
from vnpy.trader.setting import SETTINGS

def fetch_and_save_data():

    SETTINGS["database.driver"] = "sqlite"  # 强制使用 SQLite 数据库
    SETTINGS["database.database"] = "database.db"  # 数据库文件名

    # 获取平安银行，前复权，小时线数据 (2020年至今)
    df = ak.stock_zh_a_hist(symbol="000001", period="daily", start_date="20200101", end_date="20260301", adjust="qfq")
    
    if df.empty:
        print("未获取到数据，请检查网络或 AkShare 接口。")
        return

    print(f"下载完成，共 {len(df)} 条。开始清洗并存入 vn.py 数据库...")
    
    # 获取 vn.py 默认配置的数据库实例
    database = get_database()
    bars = []
    
    # 设置时区为东八区（vn.py 对时间戳要求非常严格，必须带有时区信息）
    china_tz = timezone(timedelta(hours=8))

    # 遍历 Pandas DataFrame，将其转换为 vn.py 的 BarData 对象
    for index, row in df.iterrows():
        # AkShare 返回的日期格式为 'YYYY-MM-DD'
        dt = datetime.strptime(str(row['日期']), "%Y-%m-%d")
        dt = dt.replace(tzinfo=china_tz)

        bar = BarData(
            symbol="000001",
            exchange=Exchange.SZSE,       # 深圳证券交易所
            datetime=dt,
            interval=Interval.DAILY,      # 日线级别
            volume=float(row['成交量']),
            turnover=float(row['成交额']),
            open_price=float(row['开盘']),
            high_price=float(row['最高']),
            low_price=float(row['最低']),
            close_price=float(row['收盘']),
            gateway_name="DB"             # 数据来源标记
        )
        bars.append(bar)

    # 批量保存到数据库
    database.save_bar_data(bars)
    print("数据成功存入数据库！")

if __name__ == "__main__":
    fetch_and_save_data()