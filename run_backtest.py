from datetime import datetime
from vnpy.trader.setting import SETTINGS
from vnpy_ctabacktester.engine import BacktestingEngine

# 导入你想要回测的策略 (这里使用 vn.py 自带的双均线策略作为演示)
from vnpy_ctastrategy.strategies.double_ma_strategy import DoubleMaStrategy

from Strategies.simple_boll_strategy import SimpleBollStrategy

def run_my_backtest():
    # ================= 1. 环境与数据配置 =================
    # 强制指定数据库路径，确保引擎能找到你刚刚下载的数据
    SETTINGS["database.driver"] = "sqlite"
    SETTINGS["database.database"] = "database.db"
    
    # 创建回测引擎实例
    engine = BacktestingEngine()

    # ================= 2. 设置回测参数 =================
    engine.set_parameters(
        vt_symbol="rb2410.SHFE",      # 交易品种：必须与数据库中存的名称完全一致
        interval="d",                 # K线周期：日线 (daily)
        start=datetime(2023, 10, 1),   # 回测开始时间
        end=datetime(2024, 11, 1),     # 回测结束时间
        rate=0.0001,                  # 手续费率：万分之一 (螺纹钢目前大约是万分之一)
        slippage=1.0,                 # 滑点：设为 1 个最小变动价位 (买卖各滑1个点非常真实)
        size=10,                      # 合约乘数：螺纹钢 1 手 = 10 吨 (极其重要，算错的话盈亏差10倍)
        pricetick=1.0,                # 最小变动价位：螺纹钢盘面最小跳动是 1 元
        capital=1000000               # 初始启动资金：100 万
    )

    # ================= 3. 添加策略与参数 =================
    # 设定你要测试的双均线参数组合
    strategy_setting = {
        "boll_window": 20,   # 布林带窗口大小
        "boll_dev": 2.0      # 布林带标准差倍数
    }
    # 把策略类和参数送入引擎
    engine.add_strategy(SimpleBollStrategy, strategy_setting)

    # ================= 4. 执行回测流程 =================
    print("开始加载历史数据...")
    engine.load_data()
    
    print("数据加载完成，开始撮合回测...")
    engine.run_backtesting()

    # ================= 5. 结果计算与展示 =================
    print("回测结束，开始计算资金曲线...")
    # 计算每日资金净值
    df = engine.calculate_result()
    
    # 计算详细的统计学指标 (夏普比率、最大回撤等)，并打印在控制台
    engine.calculate_statistics()
    
    # 弹出可视化的资金曲线图表
    engine.show_chart()

if __name__ == "__main__":
    run_my_backtest()