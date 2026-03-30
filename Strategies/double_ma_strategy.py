from vnpy_ctastrategy import (
    CtaTemplate,
    StopOrder,
    TickData,
    BarData,
    TradeData,
    OrderData,
    BarGenerator,
    ArrayManager,
)

class DoubleMaStrategy(CtaTemplate):
    author = "enthuswine"

    # 定义参数
    fast_window = 10
    slow_window = 30

    # 定义变量
    fast_ma = 0.0
    slow_ma = 0.0

    parameters = ["fast_window", "slow_window"]
    variables = ["fast_ma", "slow_ma"]

    def __init__(self, cta_engine, strategy_name, vt_symbol, setting):
        super().__init__(cta_engine, strategy_name, vt_symbol, setting)
        
        # K线生成器：将 Tick 合成成 Bar，或将 1m Bar 合成成 15m Bar
        self.bg = BarGenerator(self.on_bar, 15, self.on_15min_bar)
        # 时间序列容器：缓存数据计算指标
        self.am = ArrayManager()

    def on_init(self):
        self.write_log("策略初始化")
        self.load_bar(10)  # 加载10天的历史数据进行预热

    def on_start(self):
        self.write_log("策略启动")

    def on_stop(self):
        self.write_log("策略停止")

    def on_tick(self, tick: TickData):
        """Tick更新，推送到K线生成器"""
        self.bg.update_tick(tick)

    def on_bar(self, bar: BarData):
        """1分钟K线更新，推送到15分钟合成器"""
        self.bg.update_bar(bar)

    def on_15min_bar(self, bar: BarData):
        """15分钟K线逻辑（核心逻辑）"""
        am = self.am
        am.update_bar(bar)
        if not am.inited:
            return

        # 计算均线指标
        fast_ma_array = am.sma(self.fast_window, array=True)
        self.fast_ma = fast_ma_array[-1]
        
        slow_ma_array = am.sma(self.slow_window, array=True)
        self.slow_ma = slow_ma_array[-1]

        # 金叉：快线向上穿过慢线
        cross_over = (fast_ma_array[-1] > slow_ma_array[-1]) and \
                     (fast_ma_array[-2] <= slow_ma_array[-2])
        
        # 死叉：快线向下穿过慢线
        cross_below = (fast_ma_array[-1] < slow_ma_array[-1]) and \
                      (fast_ma_array[-2] >= slow_ma_array[-2])

        if cross_over:
            if self.pos == 0:
                self.buy(bar.close_price + 5, 1)  # 无仓位则买入
            elif self.pos < 0:
                self.cover(bar.close_price + 5, 1) # 有空头则平仓
                self.buy(bar.close_price + 5, 1)

        elif cross_below:
            if self.pos == 0:
                self.short(bar.close_price - 5, 1) # 无仓位则卖出
            elif self.pos > 0:
                self.sell(bar.close_price - 5, 1)  # 有多头则平仓
                self.short(bar.close_price - 5, 1)

        self.put_event() # 更新界面显示