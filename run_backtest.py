import matplotlib.pyplot as plt
import matplotlib as mpl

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
    df = engine.calculate_result()
    engine.calculate_statistics()
    

    # 解决 matplotlib 图表里的中文显示问题 (防止变成框框)
    mpl.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
    mpl.rcParams['axes.unicode_minus'] = False 

    # 从回测引擎中提取算好的每日数据
    daily_df = engine.daily_df
    
    # 开始画图
    plt.figure(figsize=(12, 6))  # 设置画布大小 (宽12，高6)
    
    # 画出资金净值曲线 (balance)
    plt.plot(daily_df.index, daily_df["balance"], label="资金余额 (Balance)", color="#e74c3c", linewidth=2)
    
    # 增加图表装饰
    plt.title(f"布林带策略回测资金曲线 - rb2410", fontsize=15)
    plt.xlabel("日期", fontsize=12)
    plt.ylabel("账户资金 (元)", fontsize=12)
    plt.grid(True, linestyle="--", alpha=0.6)  # 加上网格线
    plt.legend()  # 显示图例
    
    # 自动调整日期标签的显示角度，防止重叠
    plt.gcf().autofmt_xdate()

    # 1. 将图像保存到你的项目文件夹里
    pic_name = "boll_backtest_result.png"
    plt.savefig(pic_name, dpi=300, bbox_inches="tight")
    print(f"\n✅ 太棒了！资金曲线已成功保存为图片：{pic_name}")

    # 2. 尝试在屏幕上直接显示出来
    plt.show()

if __name__ == "__main__":
    run_my_backtest()

if __name__ == "__main__":
    run_my_backtest()