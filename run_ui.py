import sys
import os
import json
from pathlib import Path

from vnpy.event import EventEngine
from vnpy.trader.engine import MainEngine
from vnpy.trader.ui import MainWindow, create_qapp

from vnpy_datamanager import DataManagerApp
from vnpy_ctastrategy import CtaStrategyApp
from vnpy_ctabacktester import CtaBacktesterApp
from vnpy_ctp import CtpGateway 

# 这里导入你的策略类，确保路径正确
#from strategies.simple_boll_strategy import SimpleBollStrategy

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
    if config and "gateway" in config and "CTP" in config["gateway"]:
        ctp_setting = config["gateway"]["CTP"]
        # 调用主引擎的连接功能
        main_engine.connect(ctp_setting, "CTP")
    else:
        print("未检测到 CTP 自动连接配置，请在界面中手动连接。")

    #加载核心模块
    main_engine.add_app(DataManagerApp)
    # 添加 CTA 策略应用和数据管理应用
    main_engine.add_app(CtaStrategyApp)
    main_engine.add_app(CtaBacktesterApp)

    # 拿到回测引擎的底层字典，直接强行把你的策略注进去！
    #backtester_engine: CtaBacktesterApp = main_engine.get_engine("CtaBacktester")
    #backtester_engine.classes["SimpleBollStrategy"] = SimpleBollStrategy


    # 动态读取 CTP 账号密码并连接
    main_window = MainWindow(main_engine, event_engine)
    main_window.show()
    

    
    sys.exit(qapp.exec())

if __name__ == "__main__":
    main()