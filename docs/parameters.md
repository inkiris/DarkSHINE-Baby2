# Baby-2 参数与资料清单

依据本机《Readout Board Test》报告第 3、5、7、9、11、12、15 页整理。设计图、台架实测和仿真输入分别记录。后续补参数时请注明样品、板号和数据版本。

## 已知设计与待核实事项

| 项目 | 当前依据 | 写入方式 |
|---|---|---|
| Sensor | 第 3 页，Si strip，pitch 60 µm | 器件 `p_x = 60`，拟先做二维局部截面 |
| 几何 | 第 3 页照片约 24.5 × 40 mm，第 11 页标注约 24 × 40 mm | 仅供核对外形，暂不作为有源区尺寸 |
| Fan-in | 第 3 页标注 2 × 192 和两条接一路 | 384 条是设计推断。待确认物理条数、独立电极数、未键合条和对应关系，未指定相邻配对 |
| 分辨率 | 第 3 页标注 17 µm | 只作比较参考，不填入重建或模拟结果 |
| 偏置 | 第 3 页的 IV 至高压区，第 11 页板载供偏标注 0–80 V | 不据此推断工作点、耗尽电压或反偏符号 |
| ASIC | 第 3、11 页为 3 片 IDE1140，各 64 路 | 采用此方案定义 192 路接口。第 12 页的备选器件未启用 |
| 模拟板 | 第 5、9 页为两级 AD8031，标称增益幅值 3.83、1.82，基线系数 2.82 | 只作设计参数。需核对差分输入正负顺序、板卡版本、输出负载及实际标定 |
| ADC | 第 11 页标注 14 bit、2.5 MSps | 位宽与标称速率已记录。实际时钟、基准、编码和端接留空 |
| 控制 | 第 11 页为 HOLDB 同时保持、逐路读出 | 控制器、时序和引脚分配保持未选定 |

第 5、9、15 页的 0.468 V 基线、2.5 V 满量程示例、ADC 码及 Vpp/Vpeak/RMS 口径需要联合确认。第 10 页 10 MΩ 属于假负载。以上均未当作实物标定。运放 V/V 增益不能直接替代系统 counts/fC。

## 1 · 器件与仿真条件

- [ ] [器件定义](../detector/Baby2/components/device/Baby2.json) 中 `l_x/l_y/l_z` 为横跨微条、沿条、深度方向的有效尺寸，单位 µm。确认条数和读取范围后填写 `read_ele_num`，取本次独立建模的读出电极数，不能直接照抄 ADC 通道数。
- [ ] 核对植入宽度、间隙、衬底、隔离区、背面接触、非灵敏层、保护环和温度。填写 `doping`、`mesh.2D_mesh`、`read_out_contact`、偏置电极及带符号电压。二维平面模型的 `area_factor` 对应垂直求解截面的有效长度，单位 cm。
- [ ] [传感器补充表](../config/sensor.json) 记录耦合方式、电容、电阻和辐照状态等。将带温度、频率和单位的 [IV](../calibration/iv.csv)、[CV](../calibration/cv.csv) 数据路径填入相应字段。没有测量不填零。
- [ ] 参考本机 [ITk-Si-strip 示例](../../full/src/raser/components/device/ITk-Si-strip.json) 的字段和网格写法。该例网格和掺杂表达式中的位置以 cm 计，器件尺寸以 µm 计。其厚度、掺杂、温度、辐照及反偏设置不适用于直接复制。
- [ ] 目前选择单平面 `Device` 槽位。按实物补 [装置](../detector/Baby2/components/g4setup/Baby2Setup.py) 的环境材料、间距、最大步长、支撑、PCB、金属层与源。若选束流，可用 [束流草稿](../detector/Baby2/components/source/beam/Baby2Beam.json)，补粒子种类、动能（MeV）与横向半宽（µm），再将源名称指定为 `beam/Baby2Beam`。其他源要换对应类型。
- [ ] [signal 模板](../detector/Baby2/signal/config.template.json) 的 `events_per_job` 与 `generated_per_job` 二选一，补生成上限、记录条件和 Fano 涨落开关。无能量窗和符合窗时相应的 `null` 可保留。`field.voltage` 与 `irradiation_flux` 的空值按原生规则继承器件设置。工作点和辐照状态先在器件层核实。

## 2 · 读出系统

- [ ] 确认 Fan-in 原图，按 [映射约定](interfaces.md) 填写 [键合表](../calibration/bonding.csv) 与 [通道表](../calibration/channels.csv)。几何位置和读出顺序分开记录。
- [ ] [电子学](../config/electronics.json) 中填入具体板卡、输入电容、噪声谱、整形响应、输出极性、保持下垂及串扰。参考 [IDE1140 厂商资料](https://www.ideas.no/integrated-circuits/ide1140)，工作点与实测响应另行确定。
- [ ] 确认 ASIC 至板级输入的电流或电压接口，补实测等效差分转换系数。将经确认的网表及模型放入 [SPICE 目录](../hardware/spice/)，更新网表路径。现有 `.cir.in` 只含说明。
- [ ] 在 [DAQ 配置](../config/daq.json) 填控制器、触发条件、HOLDB 延时、移位时钟、MUX 建立时间与 ADC 采样时刻。补 [FMC 引脚表](../hardware/fmc_pins.csv) 和固件帧定义。
- [ ] 补 [通道标定表](../calibration/channel_calibration.csv)，由 [重建配置](../config/reconstruction.json) 选择共模校正、种子和邻道阈值、位置算法及接受区。后续多层径迹所需几何与参考面单独保留。

这些清单按环节使用。缺少板级资料不妨碍以后先研究场和电极电流。
