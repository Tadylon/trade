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

class SimpleBollStrategy(CtaTemplate):
    """
    纯粹的布林带通道突破策略
    作者：用Python的交易员 (你的名字)
    """
    author = "tadylon"

    # 定义策略参数 (在 UI 或 回测脚本中可以修改)
    boll_window = 20    # 计算布林带的K线数量 (默认20天)
    boll_dev = 2.0      # 标准差倍数 (默认2倍标准差)

    # 定义需要显示在界面上的变量
    boll_up = 0.0
    boll_down = 0.0
    boll_mid = 0.0

    parameters = ["boll_window", "boll_dev"]
    variables = ["boll_up", "boll_down", "boll_mid"]

    def __init__(self, cta_engine, strategy_name, vt_symbol, setting):
        super().__init__(cta_engine, strategy_name, vt_symbol, setting)

        # K线生成器 (合成K线)
        self.bg = BarGenerator(self.on_bar)
        # 数组管理器 (缓存历史K线，用来算指标)，缓存大小需要大于 boll_window
        self.am = ArrayManager(size=self.boll_window + 10)

    def on_init(self):
        """策略初始化"""
        self.write_log("布林带策略开始初始化")
        self.load_bar(10) # 预热加载10天的历史数据

    def on_start(self):
        """策略启动"""
        self.write_log("布林带策略正式启动")

    def on_stop(self):
        """策略停止"""
        self.write_log("布林带策略停止")

    def on_tick(self, tick: TickData):
        """Tick行情推送"""
        self.bg.update_tick(tick)

    def on_bar(self, bar: BarData):
        """K线行情推送 (核心交易逻辑写在这里)"""
        # 取消之前未成交的委托单
        self.cancel_all()

        # 把最新的K线塞进数组管理器
        am = self.am
        am.update_bar(bar)
        
        # 如果历史数据还不够算布林带的，就直接返回等待
        if not am.inited:
            return

        # ==================== 1. 计算指标 ====================
        # am.boll 会直接返回上轨和下轨
        self.boll_up, self.boll_down = am.boll(self.boll_window, self.boll_dev)
        # am.sma 计算中轨 (简单移动平均线)
        self.boll_mid = am.sma(self.boll_window)

        # ==================== 2. 交易逻辑 ====================
        # 状态 A：当前空仓 (pos == 0)
        if self.pos == 0:
            # 向上突破上轨：做多 (由于是回测下一根K线开盘发单，用Stop单最精准)
            self.buy(self.boll_up, 1, stop=True)
            # 向下击穿下轨：做空
            self.short(self.boll_down, 1, stop=True)

        # 状态 B：当前持有【多单】 (pos > 0)
        elif self.pos > 0:
            # 多单止盈/止损：价格跌破中轨，立刻卖出平仓
            self.sell(self.boll_mid, 1, stop=True)

        # 状态 C：当前持有【空单】 (pos < 0)
        elif self.pos < 0:
            # 空单止盈/止损：价格突破中轨，立刻买入平仓
            self.cover(self.boll_mid, 1, stop=True)

        # 把最新的指标数值推送到 UI 界面上更新
        self.put_event()