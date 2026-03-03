from vnpy.event import EventEngine
from vnpy.trader.engine import MainEngine
from vnpy.trader.ui import MainWindow, create_qapp

# 导入应用模块（注意：这里不需要导入 vnpy_sqlite）
from vnpy_datamanager import DataManagerApp
from vnpy_ctastrategy import CtaStrategyApp
from vnpy_ctabacktester import CtaBacktesterApp

def main():
    qapp = create_qapp()
    
    # 初始化底层的事件引擎和主引擎
    event_engine = EventEngine()
    main_engine = MainEngine(event_engine)
    
    # 添加应用模块
    main_engine.add_app(DataManagerApp)
    main_engine.add_app(CtaStrategyApp)
    main_engine.add_app(CtaBacktesterApp)
    
    # 创建并在屏幕上显示图形界面
    main_window = MainWindow(main_engine, event_engine)
    main_window.show()
    
    qapp.exec()

if __name__ == "__main__":
    main()