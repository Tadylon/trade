import akshare as ak
from datetime import datetime, timezone, timedelta
from vnpy.trader.object import BarData
from vnpy.trader.constant import Exchange, Interval
from vnpy.trader.database import get_database

# 设置北京时间时区 (vn.py 数据库强制要求)
CHINA_TZ = timezone(timedelta(hours=8))

def import_main_contract_to_vnpy(ak_symbol: str, vn_symbol: str, exchange: Exchange):
    """
    将 Akshare 的主力连续合约数据导入 vn.py 数据库
    :param ak_symbol: Akshare/新浪 认识的代码 (例如 "rb0")
    :param vn_symbol: 你希望保存在 vn.py 里的标准代码 (例如 "rb888")
    :param exchange: 交易所枚举 (例如 Exchange.SHFE)
    """
    print(f"正在从网络拉取 {ak_symbol} 的主力连续数据...")
    
    try:
        df = ak.futures_main_sina(symbol=ak_symbol)
    except Exception as e:
        print(f"网络请求失败: {e}")
        return

    if df is None or df.empty:
        print("未获取到任何数据！")
        return

    print(f"获取成功，共 {len(df)} 条。正在转换为 vn.py 格式并写入数据库...")
    
    bars = []
    database = get_database()

    # 遍历 DataFrame 的每一行
    for index, row in df.iterrows():
        try:
            # 1. 处理时间: 将 "2024-04-03" 转为带时区的 datetime 对象
            dt_str = str(row["日期"])
            dt = datetime.strptime(dt_str, "%Y-%m-%d").replace(tzinfo=CHINA_TZ)

            # 2. 组装 vn.py 标准的 BarData 对象
            # 注意：ak.futures_main_sina 返回的列名是中文
            bar = BarData(
                symbol=vn_symbol,              # 这里使用我们自定义的标准代码 (rb888)
                exchange=exchange,             # 交易所
                datetime=dt,                   # 时间
                interval=Interval.DAILY,       # 周期：日线
                open_price=float(row["开盘价"]),
                high_price=float(row["最高价"]),
                low_price=float(row["最低价"]),
                close_price=float(row["收盘价"]),
                volume=float(row["成交量"]),
                open_interest=float(row["持仓量"]), # 持仓量对于期货很重要
                gateway_name="AKSHARE"         # 标记数据来源
            )
            bars.append(bar)
        except Exception as e:
            # 防止某一天的数据有脏数据（比如空值）导致整个程序崩溃
            print(f"解析 {row.get('日期', '未知日期')} 的数据时出错跳过: {e}")
            continue

    # 3. 批量保存到数据库 (自动去重与覆盖更新)
    if bars:
        database.save_bar_data(bars)
        print(f"导入完成！成功将 {len(bars)} 根K线存入数据库。")
        print(f"现在您可以在 vn.py 的 UI 界面使用 {vn_symbol}.{exchange.value} 进行回测了！")
    else:
        print("没有可供保存的数据。")

if __name__ == "__main__":
    # 执行：把新浪的 rb0 获取下来，以 rb888 的名字存入上期所 (SHFE) 的数据库
    import_main_contract_to_vnpy(
        ak_symbol="rb0", 
        vn_symbol="rb888", 
        exchange=Exchange.SHFE
    )