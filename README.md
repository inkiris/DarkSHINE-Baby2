# DarkSHINE-Baby2

Baby-2 硅微条探测器与 192 通道读出板的仿真工程。当前为**待补参数的开发框架**。没有启动脚本、演示数据或已验证的物理结果。

先看 [待补参数与资料清单](docs/parameters.md)。优先确认传感器有效几何、偏压与键合表。各处的空值都没有被替换成假测量值。

## 数据路径

```text
                 DEVSIM 器件场          Geant4 能量沉积
                        └────────┬─────────┘
                             current.h5
                                 ↓
                       RASER 电极名 → 键合表
                                 ↓
                    3 × IDE1140 成形、同时保持
                                 ↓
                   MUX → AD8031 两级 → 14 位 ADC
                                 ↓
                       逻辑通道顺序的 192 个码
                                 ↓
                         标定、成簇、位置候选
                                 ↓
               独立真值样本 → 效率、噪声与空间残差
```

## 从哪里开始

| 目录 | 内容 | 状态 |
|---|---|---|
| [detector/Baby2](detector/Baby2/) | RASER 6 单平面器件、几何及实验模板 | 未激活 |
| [config](config/) | 传感器补充资料、电子学、DAQ、重建设置 | 已知设计值和待补字段 |
| [calibration](calibration/) | 键合、通道顺序、逐通道标定、IV/CV 表 | 模板 |
| [hardware](hardware/) | AD8031 网表及 FMC 引脚表位置 | 缺实际硬件文件 |
| [baby2](baby2/) | RASER 文件适配、映射检查、事例结构和读出流程 | 已写接口，未执行 |
| [data/raw](data/raw/) | 预留实验原始数据 | 空 |
| [output](output/) | 预留转换结果、重建数据和分析图 | 空 |

## 在这台 Mac 上

沿用上一级的 [RASER 环境入口](../raser-shell) 和 [完整源码](../full/)，目标为 Python 3.11、RASER 6.0.0、Geant4 11.3.2。无需在此项目中复制环境。不要用其他版本的 RASER 覆盖现有安装。

1. 先填写 [Baby2.json](detector/Baby2/components/device/Baby2.json) 及 [传感器补充表](config/sensor.json)。补充表存放器件资料，RASER 原生组件仍需明确填写掺杂、网格与接触。
2. 根据实际实验填写 [Baby2Setup.py](detector/Baby2/components/g4setup/Baby2Setup.py) 和所选源。分别审阅 [field 模板](detector/Baby2/field/config.template.json) 与 [signal 模板](detector/Baby2/signal/config.template.json)。将来准备就绪后，在各自目录将已补全的模板另存为 `config.json`。保留模板以备比较。
3. 原生 RASER 工作流计划**只到 current**。RASER 6 在截断工作流前会解析完整的 signal 配置。因此 signal 模板的 `readout` 至 `analysis` 仍保留上游示例兼容项。SantaCruz、Gali52、MXR608A 及示例阈值不代表 Baby-2 硬件，不用于本项目的 192 路读出。不要将整个原生 signal 链的结果解释为本板输出。
4. 用 [适配器](baby2/raser_io.py) 接入将来的 `current.h5`，通过 [键合检查](baby2/electronics/fanin.py) 后交给 [读出流程](baby2/pipeline.py)。需要为控制器、ASIC、模拟板和 ADC 提供实际模型。现阶段只定义接口，缺失时不会自动产生数据。
5. 后续 [离线重建](baby2/reconstruction/clustering.py) 只访问读出和标定数据。[性能分析](baby2/analysis/performance.py) 才将结果与独立真值匹配。详见 [数据约定](docs/interfaces.md)。

## 文件约定

- 新增项目配置里的 `null`、几何中的 `None`、CSV 空白单元格均表示待补。原生 RASER 模板里部分 `null` 表示继承器件设置或不启用选项，详见参数清单。
- 路径以本目录为基准。`Project.load(root)` 只读取本地 JSON。Python 模块没有自动运行入口，RASER 只在显式读取已有电流文件时延迟导入。
- 上游参考版本为 `5380d048ac31d4729c0a1bd9a6504b5345178eb8`。项目与上游分开维护，不需要修改安装目录或登录计算集群。
