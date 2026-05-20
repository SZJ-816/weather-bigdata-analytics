# -*- coding: utf-8 -*-
"""
全国天气数据采集脚本 (Open-Meteo API 版)
使用 requests 调用 Open-Meteo API 获取天气数据
优势：免费、无需密钥、数据规范、包含天气状况和风力
"""
import requests
import csv
import time
import random
from datetime import datetime, timedelta
import os
import concurrent.futures
from concurrent.futures import ThreadPoolExecutor

CITIES = [
    ("北京", 39.9042, 116.4074),
    ("上海", 31.2304, 121.4737),
    ("广州", 23.1291, 113.2644),
    ("深圳", 22.5431, 114.0579),
    ("杭州", 30.2741, 120.1551),
    ("西安", 34.3416, 108.9398),
    ("成都", 30.5728, 104.0668),
    ("天津", 39.3434, 117.3616),
    ("重庆", 29.5630, 106.5516),
    ("武汉", 30.5928, 114.3055),
    ("南京", 32.0603, 118.7969),
    ("沈阳", 41.8057, 123.4315),
    ("郑州", 34.7466, 113.6253),
    ("哈尔滨", 45.8038, 126.5340),
    ("济南", 36.6512, 117.1209)
]

WEATHER_CODES = {
    0: "晴朗",
    1: "主要晴朗",
    2: "部分多云",
    3: "多云",
    45: "雾",
    48: "沉积雾凇",
    51: "轻度毛毛雨",
    53: "中度毛毛雨",
    55: "重度毛毛雨",
    56: "轻度冻毛毛雨",
    57: "重度冻毛毛雨",
    61: "轻度雨",
    63: "中度雨",
    65: "重度雨",
    66: "轻度冻雨",
    67: "重度冻雨",
    71: "轻度雪",
    73: "中度雪",
    75: "重度雪",
    77: "雪粒",
    80: "轻度阵雨",
    81: "中度阵雨",
    82: "重度阵雨",
    85: "轻度雪阵雨",
    86: "重度雪阵雨",
    95: "雷暴",
    96: "轻度雷暴伴冰雹",
    99: "重度雷暴伴冰雹"
}

BASE_URL = "https://api.open-meteo.com/v1/forecast"
MAX_WORKERS = 5  # 并行线程数


def get_weather_data(lat, lon, city_name):
    """从 Open-Meteo API 获取天气数据"""
    weather_data = []
    try:
        params = {
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m",
            "daily": "temperature_2m_max,temperature_2m_min,weather_code,wind_speed_10m_max",
            "timezone": "Asia/Shanghai",
            "forecast_days": 15
        }

        # 减少超时时间，提高响应速度
        response = requests.get(BASE_URL, params=params, timeout=5)
        if response.status_code != 200:
            print(f"[FAIL] {city_name}: HTTP {response.status_code}")
            return weather_data

        data = response.json()

        current = data.get("current", {})
        current_temp = current.get("temperature_2m", "未知")
        current_weather_code = current.get("weather_code", 0)
        current_weather = WEATHER_CODES.get(current_weather_code, "未知")
        current_wind = current.get("wind_speed_10m", "未知")

        weather_data.append({
            "city": city_name,
            "type": "current",
            "temp": f"{current_temp}°C",
            "weather": current_weather,
            "wind": f"{current_wind} km/h",
            "forecast_date": "今天",
            "crawl_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })

        daily = data.get("daily", {})
        dates = daily.get("time", [])
        temp_max = daily.get("temperature_2m_max", [])
        temp_min = daily.get("temperature_2m_min", [])
        weather_codes = daily.get("weather_code", [])
        wind_max = daily.get("wind_speed_10m_max", [])

        for i in range(len(dates)):
            if i == 0:
                continue
            if i >= 15:
                break

            date_str = dates[i]
            max_t = temp_max[i] if i < len(temp_max) else "未知"
            min_t = temp_min[i] if i < len(temp_min) else "未知"
            w_code = weather_codes[i] if i < len(weather_codes) else 0
            w_weather = WEATHER_CODES.get(w_code, "未知")
            w_wind = wind_max[i] if i < len(wind_max) else "未知"

            weather_data.append({
                "city": city_name,
                "type": "forecast",
                "temp": f"{max_t}/{min_t}°C",
                "weather": w_weather,
                "wind": f"{w_wind} km/h",
                "forecast_date": date_str,
                "crawl_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })

        print(f"[OK] {city_name}: {len(weather_data)} 条记录")

    except Exception as e:
        print(f"[FAIL] {city_name}: {e}")

    return weather_data


def crawl_all_cities():
    """爬取所有城市数据（并行）"""
    all_data = []
    print("[INFO] 开始爬取全国天气数据 (Open-Meteo API 版)...")
    start_time = time.time()

    # 使用线程池并行处理
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        # 提交所有城市的爬取任务
        future_to_city = {executor.submit(get_weather_data, lat, lon, city): city for city, lat, lon in CITIES}
        
        # 收集结果
        for future in concurrent.futures.as_completed(future_to_city):
            city = future_to_city[future]
            try:
                data = future.result()
                all_data.extend(data)
            except Exception as e:
                print(f"[ERROR] {city}: {e}")

    end_time = time.time()
    print(f"[INFO] 爬取完成，用时: {end_time - start_time:.2f} 秒")
    return all_data


def save_to_csv(data, filename=None):
    """保存数据到 CSV"""
    if not data:
        print("[FAIL] 没有数据可保存")
        return
    
    # 使用绝对路径，确保保存到正确位置
    if filename is None:
        # 获取脚本所在目录的父目录的父目录，然后加上data目录
        script_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(os.path.dirname(script_dir))
        filename = os.path.join(project_root, "data", "weather_data.csv")
    
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    fieldnames = ["city", "type", "temp", "weather", "wind", "forecast_date", "crawl_time"]
    with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    print(f"[SAVE] 数据已保存：{filename} ({len(data)} 条记录)")


if __name__ == '__main__':
    data = crawl_all_cities()
    save_to_csv(data)
    print("[DONE] 天气数据爬取完成!")
