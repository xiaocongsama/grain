# Grain Hardware - 边缘网关服务

该服务是粮食仓储智能监测系统的边缘计算层，负责采集传感器数据、进行数据清洗，并通过 MQTT 协议将数据上报至云端或后端服务。

## 功能特性

- **串口数据采集**：从硬件串口（如 RS485 转串口）读取原始十六进制传感器流。
- **数据清洗与解析**：解析原始数据包，过滤异常噪点，并将物理量（温湿度）结构化。
- **断网续传/离线缓存**：当 MQTT 连接断开时，自动将数据存入本地 `offline_cache.json`，并在网络恢复后自动补传。
- **实时日志上报**：通过 MQTT 上报系统运行状态日志。

## 技术栈

- **Python 3.x**
- **PySerial**: 串口通信
- **Paho-MQTT**: MQTT 客户端

## 运行要求

1. **硬件/模拟环境**：
   - 需要一个可用的串口设备（默认为 `COM3`，请在 [edge_gateway.py](file:///f:/code/grain/grain-hardware/edge_gateway.py) 第 11 行修改）。
   - 如果没有实际硬件，可以取消代码中第 148 行的注释来模拟数据生成。

2. **MQTT Broker**：
   - 需要一个运行中的 MQTT 代理（如 Mosquitto）。
   - 默认连接地址为 `127.0.0.1:1883`。

3. **安装依赖**：
   ```bash
   pip install pyserial paho-mqtt
   ```

## 启动服务

在 `grain-hardware` 目录下执行：
```bash
python edge_gateway.py
```

## 数据流向

1. **采集**：串口读取原始字节数据。
2. **清洗**：过滤不符合物理规律的跳变数据。
3. **分发**：
   - 网络正常：发布到 MQTT 主题 `grain/sensor/data`。
   - 网络异常：保存到本地 `offline_cache.json`。
4. **恢复**：检测到 MQTT 重连后，读取缓存文件并逐条上报。
