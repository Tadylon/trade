import akshare as ak
from datetime import datetime, timezone, timedelta
from vnpy.trader.object import BarData
from vnpy.trader.constant import Exchange, Interval
from vnpy.trader.database import get_database
from vnpy.trader.setting import SETTINGS

def fetch_futures_data():
    # ================= 1. 数据库配置 =================
    SETTINGS["database.driver"] = "sqlite"
    SETTINGS["database.database"] = "database.db"  # 存在当前目录下


    symbol = "rb2410"  # 螺纹钢 2410 合约
    print(f"开始从 AkShare 下载 {symbol} 期货日线数据...")

    # ================= 2. 拉取原始数据 =================
    # 使用 Sina 的期货历史日线接口
    df = ak.futures_zh_daily_sina(symbol=symbol)
    
    if df.empty:
        print("未获取到数据，请检查合约代码是否正确或网络连接。")
        return

    print(f"下载完成，共 {len(df)} 条。开始清洗并存入 vn.py 数据库...")
    
    database = get_database()
    china_tz = timezone(timedelta(hours=8))
    bars = []

    # ================= 3. 数据清洗与对齐 =================
    for index, row in df.iterrows():
        # Sina 返回的日期列名叫 'date' (注意区别于股票的 '日期')
        dt = datetime.strptime(str(row['date']), "%Y-%m-%d")
        dt = dt.replace(tzinfo=china_tz)

        bar = BarData(
            symbol=symbol,
            exchange=Exchange.SHFE,        # 螺纹钢属于上海期货交易所 (SHFE)
            datetime=dt,
            interval=Interval.DAILY,
            volume=float(row['volume']),
            turnover=0.0,                  # Sina 期货日线通常不提供成交额，安全起见填 0
            open_interest=float(row['hold']), # 【期货特有字段】持仓量
            open_price=float(row['open']),
            high_price=float(row['high']),
            low_price=float(row['low']),
            close_price=float(row['close']),
            gateway_name="Akshare"
        )
        bars.append(bar)

    # ================= 4. 批量入库 =================
    database.save_bar_data(bars)
    print(f"成功将 {len(bars)} 条 {symbol} 的数据存入 {SETTINGS['database.database']}！")

if __name__ == "__main__":
    fetch_futures_data()