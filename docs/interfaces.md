# 数据和编号约定

## 从 RASER 取数

[适配器](../baby2/raser_io.py) 使用本机 RASER 6 的 `read_sparse_currents`，每个作业对应一份 `current.h5`。文件中 `electrodes` 给出完整电极名。事例的 `index` 是它的零基下标，电极名可能从 1 开始。按名字精确关联，不按字符串排序。

单个 [StripEvent](../baby2/events.py) 保留 `t0_s`、`dt_s`、`n_bins`、带符号 `charge_C` 和稀疏 `current_A`。行数为已存电极数，列数为时间箱数。未存电极的感应电流视为零，它们对应的读出通道仍需参与噪声和基线处理。净电荷保留原始单位，转换 fC 时乘 10¹⁵。高精度成形要使用时域电流。

## 键合与通道

三张 CSV 均使用 UTF-8、逗号分隔，保留首行英文字段名。内部编号是软件约定，实际器件丝印和固件序号须显式转换。

| 文件 | 每行的含义 |
|---|---|
| [bonding.csv](../calibration/bonding.csv) | 一个已建模读出电极。填完整 `electrode_name`、唯一物理 `strip_id`、传感器局部坐标 `x_center_um` 和逻辑 `channel_id`。不同条可以共用一个通道 |
| [channels.csv](../calibration/channels.csv) | 一个逻辑通道。`channel_id` 已列 0–191，待填归一化 `asic_id` 0–2、芯片内 `asic_input` 0–63、串行位置 `mux_order` 0–191 |
| [channel_calibration.csv](../calibration/channel_calibration.csv) | 一个逻辑通道。填基线、噪声 RMS、有符号增益和屏蔽标记（1 屏蔽，0 有效） |

[映射加载器](../baby2/electronics/fanin.py) 校验完整的 ASIC 输入、串行顺序和 RASER 电极名。它不假设同一输入对应的条数，也不做电流求和。耦合网络与负载在前端模型里处理。若采用局部少量微条模型，键合表须与该模型电极一致，不能用局部表代表完整探测器。

## 接口分工

1. [控制模型](../baby2/daq/timing.py) 给出接受或拒绝、统一保持时刻和串行选通/采样时刻。内部统一使用秒，配置中的 ns 和 µs 在实现模型时换算。当前接口针对外部触发、单路串行 ADC。
2. [ASIC](../baby2/electronics/ide1140.py) 输出按逻辑通道排列的保持幅值，再按 MUX 顺序给出板级等效差分输入。模拟基线、噪声和下垂时避免重复计入。
3. [板级与 ADC](../baby2/electronics/board.py) 按 MUX 顺序传递采样电压、原始码字。[流程](../baby2/pipeline.py) 把它们还原为逻辑通道顺序。
4. `RawEvent.adc_words` 是去掉帧头等信息后的 192 个 14 位位型，取值范围 0–16383。这一约定不预设物理电压零点或有符号编码。[固件编解码](../baby2/daq/data_format.py) 需要真实协议。
5. `EventKey` 由运行标识、作业标识和事例号组成。多扫描点时运行标识应包含参数点和种子。`Truth` 需另从入射及沉积记录建立，保留没有触发的参考事例。禁止用重建结果反填真实入射位置。用于计算效率的独立参考样本也要覆盖未产生有效沉积的入射，不能只从 `current.h5` 推出。

## 后续多层径迹

[层位置表](../config/planes.csv) 仅预留列名。每行记录层名、角色、局部原点在全局坐标系的位置（µm），以及测量方向 u 和沿条方向 v 的两个正交单位向量。分辨率须来自实际标定或有依据的模型。[拟合接口](../baby2/reconstruction/tracking.py) 接收同一事例的分层簇和排除层列表。评估 DUT 时从参考径迹拟合中排除 DUT。单层微条只提供一个测量坐标。

控制、ASIC、板级、协议、成簇、径迹和统计接口采用 Python `Protocol`，当前没有具体求解实现。
