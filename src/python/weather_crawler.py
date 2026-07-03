# -*- coding: utf-8 -*-
"""
天气数据爬虫 - 使用 Open-Meteo API 爬取全国主要城市天气数据
"""
import requests
import pandas as pd
from datetime import datetime
import os

# 全国主要城市经纬度 (纬度, 经度)
CITIES = {
    '北京': (39.9042, 116.4074),
    '上海': (31.2304, 121.4737),
    '广州': (23.1291, 113.2644),
    '深圳': (22.5431, 114.0579),
    '成都': (30.5728, 104.0668),
    '重庆': (29.4316, 106.9123),
    '武汉': (30.5928, 114.3055),
    '杭州': (30.2741, 120.1551),
    '南京': (32.0603, 118.7969),
    '西安': (34.3416, 108.9398),
    '天津': (39.3434, 117.3616),
    '苏州': (31.2989, 120.5853),
    '郑州': (34.7466, 113.6253),
    '长沙': (28.2282, 112.9388),
    '沈阳': (41.8057, 123.4328),
}

API_URL = "https://api.open-meteo.com/v1/forecast"

def crawl_weather(city, lat, lon):
    """爬取单个城市天气数据"""
    params = {
        'latitude': lat,
        'longitude': lon,
        'current': 'temperature_2m,weather_code,wind_speed_10m',
        'daily': 'temperature_2m_max,temperature_2m_min,weather_code,wind_speed_10m_max',
        'timezone': 'Asia/Shanghai',
        'forecast_days': 14
    }
    
    try:
        response = requests.get(API_URL, params=params, timeout=10)
        data = response.json()
        
        records = []
        crawl_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # 当前天气
        current = data.get('current', {})
        current_temp = current.get('temperature_2m', 0)
        current_weather = weather_code_to_text(current.get('weather_code', 0))
        current_wind = current.get('wind_speed_10m', 0)
        
        records.append({
            'city': city,
            'type': 'current',
            'temp': f"{current_temp}°C",
            'weather': current_weather,
            'wind': f"{current_wind} km/h",
            'forecast_date': '今天',
            'crawl_time': crawl_time
        })
        
        # 预报天气
        daily = data.get('daily', {})
        dates = daily.get('time', [])
        max_temps = daily.get('temperature_2m_max', [])
        min_temps = daily.get('temperature_2m_min', [])
        weather_codes = daily.get('weather_code', [])
        max_winds = daily.get('wind_speed_10m_max', [])
        
        for i, date in enumerate(dates[1:8], 1):  # 7天预报
            records.append({
                'city': city,
                'type': 'forecast',
                'temp': f"{max_temps[i]}/{min_temps[i]}°C",
                'weather': weather_code_to_text(weather_codes[i]),
                'wind': f"{max_winds[i]} km/h",
                'forecast_date': date,
                'crawl_time': crawl_time
            })
        
        return records
    except Exception as e:
        print(f"  爬取 {city} 失败: {e}")
        return []

def weather_code_to_text(code):
    """天气代码转文字"""
    weather_map = {
        0: '晴朗', 1: '晴间多云', 2: '多云', 3: '阴天',
        45: '雾', 48: '霜雾',
        51: '轻度阵雨', 53: '阵雨', 55: '强阵雨',
        61: '小雨', 63: '中雨', 65: '大雨',
        71: '小雪', 73: '中雪', 75: '大雪',
        80: '轻度阵雨', 81: '中度阵雨', 82: '强阵雨',
        95: '雷暴', 96: '雷暴伴冰雹', 99: '强雷暴'
    }
    return weather_map.get(code, '未知')

def main():
    print("=" * 50)
    print("  天气数据爬虫 - Open-Meteo API")
    print("=" * 50)
    
    all_data = []
    
    for city, (lat, lon) in CITIES.items():
        print(f"正在爬取 {city}...")
        records = crawl_weather(city, lat, lon)
        all_data.extend(records)
    
    if all_data:
        df = pd.DataFrame(all_data)
        
        # 输出路径
        output_dir = os.path.dirname(os.path.abspath(__file__)) + "/../src/data"
        os.makedirs(output_dir, exist_ok=True)
        output_file = os.path.join(output_dir, "weather_data.csv")
        
        df.to_csv(output_file, index=False, encoding='utf-8')
        print(f"\n成功爬取 {len(all_data)} 条记录")
        print(f"数据已保存到: {output_file}")
        print(f"\n城市数量: {df['city'].nunique()}")
        print(f"当前天气城市数: {len(df[df['type']=='current'])}")
    else:
        print("\n爬取失败，请检查网络连接")

if __name__ == "__main__":
    main()