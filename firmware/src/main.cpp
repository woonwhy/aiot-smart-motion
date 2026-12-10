#include <Arduino.h>
#include <Wire.h>
#include <WiFi.h>
#include <PubSubClient.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>
#include "secrets.h"
Adafruit_MPU6050 mpu;
WiFiClient net;
PubSubClient mqtt(net);
unsigned long lastSample=0,lastConnect=0,seq=0;
void setup(){
  Serial.begin(115200); Wire.begin(41,40);
  if(!mpu.begin(0x68,&Wire)){Serial.println("MPU6050 not found");while(true)delay(1000);}
  mpu.setAccelerometerRange(MPU6050_RANGE_8_G);
  mpu.setGyroRange(MPU6050_RANGE_500_DEG);
  mpu.setFilterBandwidth(MPU6050_BAND_21_HZ);
  WiFi.mode(WIFI_STA); WiFi.setAutoReconnect(true); WiFi.begin(WIFI_SSID,WIFI_PASSWORD);
  mqtt.setServer("test.mosquitto.org",1883); mqtt.setSocketTimeout(3);
  mqtt.setBufferSize(512);
}
void loop(){
  unsigned long now=millis();
  if(WiFi.status()!=WL_CONNECTED){if(now-lastConnect>=5000){lastConnect=now;WiFi.reconnect();Serial.println("Waiting for WiFi");}return;}
  if(!mqtt.connected() && now-lastConnect>=5000){lastConnect=now;String id="cn466-"+WiFi.macAddress();Serial.println(mqtt.connect(id.c_str())?"MQTT connected":"MQTT failed");}
  mqtt.loop();
  if(now-lastSample<100)return;lastSample=now;
  sensors_event_t a,g,t;mpu.getEvent(&a,&g,&t);
  char msg[256];snprintf(msg,sizeof(msg),"{\"ax\":%.4f,\"ay\":%.4f,\"az\":%.4f,\"gx\":%.4f,\"gy\":%.4f,\"gz\":%.4f,\"seq\":%lu}",a.acceleration.x,a.acceleration.y,a.acceleration.z,g.gyro.x,g.gyro.y,g.gyro.z,seq++);
  Serial.println(msg);if(mqtt.connected())mqtt.publish(TOPIC_BASE "/sensor",msg);
}
