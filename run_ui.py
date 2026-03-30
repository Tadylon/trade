import sys
import json
from pathlib import Path

from vnpy.event import EventEngine
from vnpy.trader.engine import MainEngine
from vnpy.trader.ui import MainWindow, create_qapp

from vnpy_datamanager import DataManagerApp
from vnpy_ctastrategy import CtaStrategyApp
from vnpy_ctabacktester import CtaBacktesterApp
from vnpy_ctp import CtpGateway 



def load_config(file_path: str="config.json") -> dict:
    """加载配置文件"""
    config_path = Path(__file__).parent / file_path
    if not config_path.exists():
        print("配置文件 config.json 不存在，请检查！")
        sys.exit(1)

    with open(config_path, "r", encoding="utf-8") as f:
        config = json.load(f)
    return config

def main():
    qapp = create_qapp()    
    event_engine = EventEngine()
    main_engine = MainEngine(event_engine)
    main_engine.add_gateway(CtpGateway) 

    config = load_config()

    # 动态读取 CTP 账号密码并连接
    main_engine.connect(config["gateway"]["CTP"],"CTP")

    #加载核心模块
    main_engine.add_app(DataManagerApp)
    # 添加 CTA 策略应用和数据管理应用
    cta_engine = main_engine.add_app(CtaStrategyApp)
    main_engine.add_app(CtaBacktesterApp)
    #动态加载策略配置
    start_cfg = config["strategy"]

    # 动态读取 CTP 账号密码并连接
    main_window = MainWindow(main_engine, event_engine)
    main_window.show()
    
    sys.exit(qapp.exec())

if __name__ == "__main__":
    main()