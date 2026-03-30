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

class DoubleSmaStrategy(CtaTemplate):
    author = "Tadylon"

    # 定义策略参数（可以在 UI 界面修改）
    fast_window = 10
    slow_window = 30

    # 定义策略变量（实时观察）
    fast_ma0 = 0.0
    fast_ma1 = 0.0
    slow_ma0 = 0.0
    slow_ma1 = 0.0

    parameters = ["fast_window", "slow_window"]
    variables = ["fast_ma0", "fast_ma1", "slow_ma0", "slow_ma1"]

    def __init__(self, cta_engine, strategy_name, vt_symbol, setting):
        super().__init__(cta_engine, strategy_name, vt_symbol, setting)

        self.bg = BarGenerator(self.on_bar)
        self.am = ArrayManager()

    def on_init(self):
        """策略初始化：加载历史数据并计算均线"""
        self.write_log("策略初始化")
        self.load_bar(10)

    def on_start(self):
        """策略启动"""
        self.write_log("策略启动")

    def on_stop(self):
        """策略停止"""
        self.write_log("策略停止")

    def on_tick(self, tick: TickData):
        """收到 Tick 行情（暂时不处理，转发给 BarGenerator）"""
        self.bg.update_tick(tick)

    def on_bar(self, bar: BarData):
        """收到 K 线"""
        am = self.am
        am.update_bar(bar)
        if not am.inited:
            return

        # 计算均线数值
        fast_ma = am.sma(self.fast_window, array=True)
        self.fast_ma0 = fast_ma[-1]  # 当前时刻均线
        self.fast_ma1 = fast_ma[-2]  # 上一时刻均线

        slow_ma = am.sma(self.slow_window, array=True)
        self.slow_ma0 = slow_ma[-1]
        self.slow_ma1 = slow_ma[-2]

        # 核心逻辑：金叉买入，死叉卖出
        cross_over = self.fast_ma0 > self.slow_ma0 and self.fast_ma1 <= self.slow_ma1
        cross_below = self.fast_ma0 < self.slow_ma0 and self.fast_ma1 >= self.slow_ma1

        if cross_over:
            if self.pos == 0:
                self.buy(bar.close_price, 100) # 无持仓则买入
            elif self.pos < 0:
                self.cover(bar.close_price, abs(self.pos)) # 有空头先平空
                self.buy(bar.close_price, 100)

        elif cross_below:
            if self.pos == 0:
                self.sell(bar.close_price, 100) # 无持仓则做空
            elif self.pos > 0:
                self.sell(bar.close_price, self.pos) # 有多头先平多
                self.short(bar.close_price, 100)

        self.put_event() # 更新 UI 界面