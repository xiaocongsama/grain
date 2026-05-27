package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"math/rand"
	"time"

	mqtt "github.com/eclipse/paho.mqtt.golang"
)

type moistureSample struct {
	Moisture float64 `json:"moisture"`
	Temp     float64 `json:"temp"`
}

type pmSample struct {
	PM1  int `json:"pm1_0"`
	PM25 int `json:"pm2_5"`
	PM10 int `json:"pm10"`
}

type tempHumiSample struct {
	Temp     float64 `json:"temp"`
	Humidity float64 `json:"humidity"`
}

type cableSample struct {
	T1 float64 `json:"t1"`
	T2 float64 `json:"t2"`
	T3 float64 `json:"t3"`
}

type payload struct {
	MoistureDetector   []moistureSample `json:"moisture_detector"`
	CO2                []float64        `json:"co2"`
	O2                 []float64        `json:"o2"`
	PH3                []float64        `json:"ph3"`
	PM                 []pmSample       `json:"pm"`
	TempHumidity       []tempHumiSample `json:"temp_humidity"`
	TempHumidityCable  []cableSample    `json:"temp_humidity_cable"`
	DriverID           string           `json:"driver_id"`
	NetworkType        string           `json:"network_type"`
}

func jitter(base, delta float64) float64 {
	return base + (rand.Float64()*2-1)*delta
}

func buildPayload(driverID, networkType string) payload {
	return payload{
		MoistureDetector: []moistureSample{
			{Moisture: jitter(14, 0.4), Temp: jitter(21.6, 0.3)},
		},
		CO2: []float64{500 + rand.Float64()*40},
		O2:  []float64{jitter(20.9, 0.05)},
		PH3: []float64{rand.Float64() * 0.2},
		PM: []pmSample{
			{
				PM1:  5 + rand.Intn(5),
				PM25: 6 + rand.Intn(5),
				PM10: 7 + rand.Intn(5),
			},
		},
		TempHumidity: []tempHumiSample{
			{Temp: jitter(21.6, 0.5), Humidity: jitter(64.2, 2)},
		},
		TempHumidityCable: []cableSample{
			{T1: jitter(29.48, 0.3), T2: jitter(29.98, 0.3), T3: jitter(29.58, 0.3)},
		},
		DriverID:    driverID,
		NetworkType: networkType,
	}
}

func main() {
	broker := flag.String("broker", "tcp://175.24.227.49:1883", "MQTT broker 地址")
	topic := flag.String("topic", "", "主题；默认 granary/<driver>/telemetry")
	driver := flag.String("driver", "m2Yc2W_user01", "driver_id，须与 JSON 内 driver_id 一致")
	network := flag.String("network", "ethernetport", "network_type")
	interval := flag.Duration("interval", 5*time.Second, "发布间隔")
	user := flag.String("user", "admin", "MQTT 用户名")
	pass := flag.String("pass", "public", "MQTT 密码")
	clientID := flag.String("client-id", "granary-mqtt-simulator", "MQTT Client ID")
	qos := flag.Int("qos", 1, "QoS 0-2")
	flag.Parse()

	if *topic == "" {
		*topic = fmt.Sprintf("granary/%s/telemetry", *driver)
	}

	opts := mqtt.NewClientOptions().AddBroker(*broker).SetClientID(*clientID)
	if *user != "" {
		opts.SetUsername(*user)
	}
	if *pass != "" {
		opts.SetPassword(*pass)
	}

	c := mqtt.NewClient(opts)
	if token := c.Connect(); token.Wait() && token.Error() != nil {
		panic(token.Error())
	}
	defer c.Disconnect(250)

	publish := func() {
		p := buildPayload(*driver, *network)
		b, err := json.Marshal(p)
		if err != nil {
			fmt.Println("json error:", err)
			return
		}
		tok := c.Publish(*topic, byte(*qos), false, b)
		tok.Wait()
		if tok.Error() != nil {
			fmt.Println("publish error:", tok.Error())
			return
		}
		fmt.Printf("[%s] %s (%d B)\n", time.Now().Format(time.RFC3339), *topic, len(b))
	}

	publish()
	ticker := time.NewTicker(*interval)
	defer ticker.Stop()
	for range ticker.C {
		publish()
	}
}
