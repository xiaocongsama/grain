import serial
import time
import json
import struct
import paho.mqtt.client as mqtt
import os
from datetime import datetime
import sys

# 尝试导入 KAG 推理引擎 (用于边缘端可解释性决策)
try:
    sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'grain-ai-decision'))
    from kag_engine import KAGInferenceEngine
except ImportError:
    KAGInferenceEngine = None

# ================= 配置参数 =================
# 串口配置 (根据实际硬件端口修改，Windows通常是COMx，Linux是/dev/ttyUSBx)
SERIAL_PORT = 'COM3'  
SERIAL_BAUDRATE = 9600

# MQTT 配置
MQTT_BROKER = '127.0.0.1' # 本地Broker或服务器IP
MQTT_PORT = 1883
MQTT_TOPIC_DATA = 'grain/sensor/data'
MQTT_TOPIC_LOG = 'grain/system/log'

# 缓存文件路径 (用于断网续传)
CACHE_FILE = 'offline_cache.json'

class EdgeGateway:
    def __init__(self):
        # 初始化串口
        try:
            self.ser = serial.Serial(SERIAL_PORT, SERIAL_BAUDRATE, timeout=1)
            print(f"[系统] 串口 {SERIAL_PORT} 已打开")
        except Exception as e:
            print(f"[错误] 串口打开失败: {e}")
            self.ser = None

        # 初始化 MQTT 客户端
        self.client = mqtt.Client()
        self.client.on_connect = self.on_mqtt_connect
        self.client.on_disconnect = self.on_mqtt_disconnect
        
        # 初始化 KAG 推理引擎 (边缘智能核心)
        if KAGInferenceEngine:
            self.kag_engine = KAGInferenceEngine()
            print("[系统] 边缘智能 KAG 推理引擎已加载")
        else:
            self.kag_engine = None
            print("[警告] KAG 推理引擎未找到，将使用默认阈值逻辑")
        
        # 尝试连接 MQTT
        try:
            self.client.connect(MQTT_BROKER, MQTT_PORT, 60)
            self.client.loop_start() # 启动后台循环
            self.is_connected = True
        except Exception as e:
            print(f"[警告] MQTT 初始连接失败，进入离线模式: {e}")
            self.is_connected = False

    # ================= MQTT 回调处理 =================
    def on_mqtt_connect(self, client, userdata, flags, rc):
        print(f"[系统] MQTT 已连接，结果码: {rc}")
        self.is_connected = True
        # 连接成功后，检查是否有离线缓存需要上传
        self.upload_cached_data()

    def on_mqtt_disconnect(self, client, userdata, rc):
        print(f"[系统] MQTT 连接断开，切换至离线缓存模式")
        self.is_connected = False

    # ================= 核心功能1：数据清洗与解析 =================
    def parse_sensor_data(self, raw_hex):
        """
        模拟解析传感器协议
        假设协议格式: 帧头(2字节) + 温度(2字节) + 湿度(2字节) + 校验位(1字节)
        示例数据: 0xFF 0xFF 0x01 0x2C (30.0℃) 0x02 0x58 (60.0%) 0x00
        """
        try:
            # 1. 数据清洗：去除非字节数据和异常噪点
            if len(raw_hex) < 7:
                return None
            
            # 2. 解析十六进制 (使用 struct 解包)
            # '>H' 表示大端模式无符号短整型
            # 这里仅为模拟，实际需根据硬件协议调整
            temp_raw = (raw_hex[2] << 8) + raw_hex[3]
            humi_raw = (raw_hex[4] << 8) + raw_hex[5]
            
            # 转换为实际物理量 (假设除以10)
            temperature = temp_raw / 10.0
            humidity = humi_raw / 10.0
            
            # 3. 异常值过滤 (物理极值判断)
            if not (-20 <= temperature <= 60) or not (0 <= humidity <= 100):
                print(f"[清洗] 发现异常噪点数据，已丢弃: {raw_hex}")
                return None
                
            return {
                "temp": temperature,
                "humi": humidity,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
        except Exception as e:
            print(f"[错误] 解析失败: {e}")
            return None

    # ================= 核心功能2：断网缓存与续传 =================
    def save_to_cache(self, data):
        """将数据保存到本地JSON文件"""
        cache_list = []
        if os.path.exists(CACHE_FILE):
            try:
                with open(CACHE_FILE, 'r', encoding='utf-8') as f:
                    cache_list = json.load(f)
            except:
                pass
        
        cache_list.append(data)
        with open(CACHE_FILE, 'w', encoding='utf-8') as f:
            json.dump(cache_list, f)
        print(f"[缓存] 数据已存入本地: {data}")

    def upload_cached_data(self):
        """网络恢复后，上传积压数据"""
        if not os.path.exists(CACHE_FILE):
            return
            
        try:
            with open(CACHE_FILE, 'r', encoding='utf-8') as f:
                cache_list = json.load(f)
            
            if cache_list:
                print(f"[续传] 正在上传 {len(cache_list)} 条积压数据...")
                for data in cache_list:
                    # 重新发布消息，标记为离线数据
                    payload = json.dumps(data)
                    self.client.publish(MQTT_TOPIC_DATA, payload=payload, qos=1)
                    time.sleep(0.1) # 防止发送过快
                
                # 上传完成后清空文件
                os.remove(CACHE_FILE)
                print("[续传] 缓存清空成功")
        except Exception as e:
            print(f"[错误] 续传失败: {e}")

    # ================= 主循环 =================
    def run(self):
        print("[系统] 边缘网关主程序启动...")
        while True:
            if self.ser and self.ser.in_waiting > 0:
                # 读取一行原始数据 (模拟读取十六进制流)
                try:
                    # 这里的 read() 读取的是 bytes 类型
                    raw_data = self.ser.read(7) 
                    
                    # 演示用：如果是演示环境没有硬件，可以取消下面这行的注释来模拟数据
                    # raw_data = bytes([0xFF, 0xFF, 0x01, 0x2C, 0x02, 0x58, 0x00]) 

                    # 1. 解析与清洗
                    sensor_data = self.parse_sensor_data(raw_data)
                    
                    if sensor_data:
                        # 打印日志供演示展示
                        print(f"[采集] 温度: {sensor_data['temp']}℃, 湿度: {sensor_data['humi']}%")
                        
                        # 【边缘智能展示】当检测到异常数据时，调用 KAG 引擎进行可解释性推理
                        if self.kag_engine and (sensor_data['temp'] > 28.0 or sensor_data['humi'] > 70.0):
                            print("\033[1;33m[警告] 检测到粮温/湿度异常，触发 KAG 引擎边缘推理...\033[0m")
                            self.kag_engine.run_demo({
                                "temperature": sensor_data['temp'],
                                "humidity": sensor_data['humi']
                            })

                        # 2. 数据上报或缓存
                        payload = json.dumps(sensor_data)
                        
                        if self.is_connected:
                            # 在线：直接发布
                            self.client.publish(MQTT_TOPIC_DATA, payload=payload, qos=1)
                            # 模拟发送系统日志
                            self.client.publish(MQTT_TOPIC_LOG, payload=f"数据正常: {sensor_data['temp']}℃")
                        else:
                            # 离线：存入本地
                            self.save_to_cache(sensor_data)
                            
                except Exception as e:
                    print(f"[错误] 读取异常: {e}")
            
            time.sleep(0.1)

# 启动程序
if __name__ == "__main__":
    gateway = EdgeGateway()
    gateway.run()