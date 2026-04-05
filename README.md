这是一个基于 vn.py 的量化交易项目的推荐目录结构。这个结构旨在帮助你清晰地组织代码、配置和数据，使得项目更易于维护和扩展.

整个项目的结构

```python
my_quant_project/               # 你的项目根目录 (你现在的 test 文件夹)
│
├── .vntrader/                  # [自动生成] vn.py 运行时的缓存和全局配置 (如 vt_setting.json)
│
├── config/                     # [配置中心] 所有的配置文件
│   ├── config.json             # 实盘启动的总控制面板 (账号、密码、启用的策略)
│   └── risk_setting.json       # (可选) 风控配置，比如单日最大亏损限制
│
├── data/                       # [数据仓库]
│   └── test.db                 # 你用 AkShare 下载的历史 SQLite 数据库
│
├── logs/                       # [日志中心]
│   └── trade_20260330.log      # (建议配置) 程序运行的日志输出，方便报错时溯源
│
├── scripts/                    # [工具脚本] 各种不直接参与交易的脏活累活
│   ├── download_data.py        # 你的历史数据下载器
│   ├── run_backtesting.py      # 代码版的回测脚本 (脱离 UI 批量跑回测)
│   └── run_optimization.py     # 寻找最优参数的脚本
│
├── strategies/                 # [策略兵工厂] 只放纯粹的策略逻辑代码
│   ├── __init__.py             # 告诉 Python 这是一个包 (里面留空即可)
│   ├── double_sma_strategy.py  # 你的双均线策略
│   └── turtle_strategy.py      # 未来写的海龟策略等
│
├── main.py                     # [实盘入口] 无头模式，读取 config，连接 CTP，挂载策略
├── run_ui.py                   # [研究入口] 带界面的启动脚本，用于看图表和手动调参
│
├── requirements.txt            # [环境清单] 记录项目依赖库 (akshare, vnpy, pandas 等)
└── .gitignore                  # [Git 忽略配置] 极其重要！防止你把 config.json 和巨大的 .db 文件传到 GitHub 上泄漏密码
```

目前你已经有了一个基本的目录结构，接下来可以按照以下步骤来完善你的项目：

1. **配置文件**：在 `config/` 目录下创建 `config.json`，并填入你的 CTP 账号信息和策略启用配置。比如：

```json
{
  "ctp": {
    "broker_id": "你的经纪商ID",
    "investor_id": "你的投资者ID",
    "password": "你的密码",
    "td_address": "CTP交易服务器地址",
    "md_address": "CTP行情服务器地址"
  },
  "strategies": {
    "double_sma_strategy": {
      "enabled": true,
      "fast_window": 10,
      "slow_window": 30
    }
  }
}
```

2. **策略代码**：在 `strategies/` 目录下创建 `double_sma_strategy.py`，并实现你的双均线策略逻辑。确保这个文件只包含策略相关的代码，不要混入数据处理或配置读取的逻辑。

3. **实盘入口**：在 `main.py` 中编写代码，读取 `config.json`，连接 CTP，创建策略实例，并启动 vn.py 的事件循环。

4. **工具脚本**：在 `scripts/` 目录下编写你的数据下载器和回测脚本。确保这些脚本可以独立运行，不依赖于实盘环境。

5. **日志配置**：在 `logs/` 目录下配置日志输出，确保在实盘运行时能够记录关键事件和错误信息，方便后续分析。

通过这样的目录结构，你的项目将会更加清晰和有条理，方便你在未来进行维护和扩展。记得在 `.gitignore` 文件中添加 `config/` 和 `data/` 目录，以防止敏感信息和大文件被上传到 GitHub 上。
