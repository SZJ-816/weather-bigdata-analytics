# -*- coding: utf-8 -*-
"""
Flask Web可视化应用 - 天气数据分析展示
包含：首页、当前天气、预报、统计分析、热门城市、HDFS上传等页面
"""
import os
import pandas as pd
import matplotlib.pyplot as plt
from flask import Flask, render_template, jsonify, request, send_file
from datetime import datetime
import io
import base64

app = Flask(__name__)
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../src/data/weather_data.csv")

def load_data():
    if os.path.exists(DATA_FILE):
        return pd.read_csv(DATA_FILE)
    return None

def create_temp_chart(df):
    fig, ax = plt.subplots(figsize=(12, 8))
    current = df[df['type'] == 'current'].copy()
    current['temp_num'] = current['temp'].str.replace('°C', '').str.split('/').str[0].astype(float)
    current = current.sort_values('temp_num', ascending=True)
    
    colors = ['#ff6b6b' if t >= 30 else '#4ecdc4' if t >= 20 else '#45b7d1' for t in current['temp_num']]
    bars = ax.barh(current['city'], current['temp_num'], color=colors)
    ax.set_xlabel('Temperature (°C)', fontsize=12)
    ax.set_title('各城市当前气温排名', fontsize=16, fontweight='bold')
    
    for bar, temp in zip(bars, current['temp_num']):
        ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height()/2, f'{temp}°C', va='center')
    
    plt.tight_layout()
    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
    plt.close()
    buf.seek(0)
    return base64.b64encode(buf.getvalue()).decode()

def create_weather_dist_chart(df):
    fig, ax = plt.subplots(figsize=(8, 8))
    weather = df[df['type'] == 'current']['weather'].value_counts()
    colors = ['#ff6b6b', '#4ecdc4', '#45b7d1', '#96ceb4', '#ffeaa7', '#dfe6e9', '#a29bfe']
    wedges, texts, autotexts = ax.pie(weather.values, labels=weather.index, autopct='%1.1f%%', colors=colors[:len(weather)])
    ax.set_title('天气类型分布', fontsize=14, fontweight='bold')
    
    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
    plt.close()
    buf.seek(0)
    return base64.b64encode(buf.getvalue()).decode()

def create_forecast_chart(df):
    fig, ax = plt.subplots(figsize=(14, 6))
    forecast = df[df['type'] == 'forecast']
    cities = ['北京', '上海', '广州', '深圳', '成都']
    
    for city in cities:
        city_data = forecast[forecast['city'] == city].head(7)
        if not city_data.empty:
            city_data = city_data.copy()
            city_data['temp_num'] = city_data['temp'].str.replace('°C', '').str.split('/').str[0].astype(float)
            ax.plot(city_data['forecast_date'], city_data['temp_num'], marker='o', linewidth=2, label=city)
    
    ax.set_xlabel('Date', fontsize=12)
    ax.set_ylabel('Temperature (°C)', fontsize=12)
    ax.set_title('主要城市7天天气预报', fontsize=14, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    
    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
    plt.close()
    buf.seek(0)
    return base64.b64encode(buf.getvalue()).decode()

@app.route('/')
def index():
    df = load_data()
    if df is None:
        return render_template('error.html', message='数据文件不存在，请先运行爬虫')
    
    current = df[df['type'] == 'current']
    stats = {
        'city_count': len(current),
        'record_count': len(df),
        'update_time': current['crawl_time'].iloc[0] if len(current) > 0 else '-'
    }
    
    return render_template('index.html', stats=stats)

@app.route('/current')
def current_weather():
    df = load_data()
    if df is None:
        return render_template('error.html', message='数据文件不存在')
    
    current = df[df['type'] == 'current'].copy()
    current['temp_num'] = current['temp'].str.replace('°C', '').str.split('/').str[0].astype(float)
    current = current.sort_values('temp_num', ascending=False)
    
    return render_template('current.html', data=current.to_dict('records'))

@app.route('/forecast')
def forecast():
    df = load_data()
    if df is None:
        return render_template('error.html', message='数据文件不存在')
    
    forecast = df[df['type'] == 'forecast'].copy()
    cities = forecast['city'].unique()
    
    return render_template('forecast.html', data=forecast.to_dict('records'), cities=cities)

@app.route('/analysis')
def analysis():
    df = load_data()
    if df is None:
        return render_template('error.html', message='数据文件不存在')
    
    temp_chart = create_temp_chart(df)
    dist_chart = create_weather_dist_chart(df)
    forecast_chart = create_forecast_chart(df)
    
    return render_template('analysis.html', 
                         temp_chart=temp_chart,
                         dist_chart=dist_chart,
                         forecast_chart=forecast_chart)

@app.route('/cities')
def cities():
    df = load_data()
    if df is None:
        return render_template('error.html', message='数据文件不存在')
    
    current = df[df['type'] == 'current'].copy()
    current['temp_num'] = current['temp'].str.replace('°C', '').str.split('/').str[0].astype(float)
    
    avg_temp = current.groupby('city')['temp_num'].mean().sort_values(ascending=False)
    max_temp = current.groupby('city')['temp_num'].max()
    min_temp = current.groupby('city')['temp_num'].min()
    weather_dist = current.groupby(['city', 'weather']).size().reset_index(name='count')
    
    cities_data = []
    for city in avg_temp.index:
        cities_data.append({
            'city': city,
            'avg_temp': round(avg_temp[city], 1),
            'max_temp': max_temp[city],
            'min_temp': min_temp[city]
        })
    
    return render_template('cities.html', cities=cities_data, weather_dist=weather_dist.to_dict('records'))

@app.route('/hdfs')
def hdfs_page():
    return render_template('hdfs.html')

@app.route('/api/weather/current')
def api_current():
    df = load_data()
    if df is None:
        return jsonify({'error': '数据不存在'})
    
    current = df[df['type'] == 'current']
    return jsonify({'count': len(current), 'data': current.to_dict('records')})

@app.route('/api/weather/forecast')
def api_forecast():
    df = load_data()
    if df is None:
        return jsonify({'error': '数据不存在'})
    
    forecast = df[df['type'] == 'forecast']
    return jsonify({'count': len(forecast), 'data': forecast.to_dict('records')})

@app.route('/api/weather/avg-temp')
def api_avg_temp():
    df = load_data()
    if df is None:
        return jsonify({'error': '数据不存在'})
    
    current = df[df['type'] == 'current'].copy()
    current['temp_num'] = current['temp'].str.replace('°C', '').str.split('/').str[0].astype(float)
    avg_temp = current.groupby('city')['temp_num'].mean().sort_values(ascending=False)
    
    result = [{'city': city, 'avg_temp': round(temp, 1)} for city, temp in avg_temp.items()]
    return jsonify({'data': result})

@app.route('/api/chart/temp')
def chart_temp():
    df = load_data()
    if df is None:
        return jsonify({'error': '数据不存在'})
    
    chart = create_temp_chart(df)
    return jsonify({'chart': chart})

@app.route('/api/chart/distribution')
def chart_distribution():
    df = load_data()
    if df is None:
        return jsonify({'error': '数据不存在'})
    
    chart = create_weather_dist_chart(df)
    return jsonify({'chart': chart})

@app.route('/api/chart/forecast')
def chart_forecast():
    df = load_data()
    if df is None:
        return jsonify({'error': '数据不存在'})
    
    chart = create_forecast_chart(df)
    return jsonify({'chart': chart})

@app.route('/api/hdfs/upload', methods=['POST'])
def api_hdfs_upload():
    df = load_data()
    if df is None:
        return jsonify({'success': False, 'message': '数据不存在'})
    
    return jsonify({
        'success': True, 
        'message': 'HDFS上传功能演示成功（实际需要配置Hadoop环境）',
        'file': DATA_FILE,
        'record_count': len(df)
    })

@app.route('/about')
def about():
    members = [
        {'name': '张逸飞', 'role': '项目负责人'},
        {'name': '宋子珺', 'role': '前端开发'},
        {'name': '袁嘉豪', 'role': '后端开发'},
        {'name': '孙宸宇', 'role': '数据处理'},
        {'name': '游文博', 'role': '测试运维'}
    ]
    return render_template('about.html', members=members)

@app.route('/health')
def health():
    return jsonify({'service': 'weather-visualization', 'status': 'ok'})

if __name__ == '__main__':
    print("==================================================")
    print("  天气数据可视化服务启动")
    print("  访问地址: http://localhost:5000")
    print("==================================================")
    app.run(host='0.0.0.0', port=5000, debug=False)