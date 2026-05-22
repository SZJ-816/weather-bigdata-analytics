# -*- coding: utf-8 -*-
"""
天气数据可视化Flask应用
提供Web界面展示天气分析结果
"""
from flask import Flask, render_template, jsonify, send_file, g
import pandas as pd
import matplotlib.pyplot as plt
import base64
import io
import os
import sys
import warnings
import time
from datetime import datetime

# 设置控制台输出编码
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

warnings.filterwarnings("ignore")

# 设置matplotlib后端为非交互式
import matplotlib
matplotlib.use('Agg')

# 配置中文字体 (Windows: SimHei, Mac: Heiti TC)
plt.rcParams["font.family"] = "SimHei"
plt.rcParams["axes.unicode_minus"] = False
plt.style.use("ggplot")

app = Flask(__name__)

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(PROJECT_ROOT, "data", "weather_data.csv")
IMAGES_DIR = os.path.join(PROJECT_ROOT, "visual_results")

os.makedirs(IMAGES_DIR, exist_ok=True)

# 缓存机制
cache = {
    'temp_chart': None,
    'dist_chart': None,
    'trend_chart': None,
    'city_dist_chart': None,
    'temp_range_chart': None,
    'weather_data': None,
    'detail_weather_data': None,
    'last_update': 0
}

CACHE_DURATION = 60  # 缓存时间（秒）

def parse_temp(temp_str):
    """解析温度字符串，提取最高温度"""
    if pd.isna(temp_str) or not isinstance(temp_str, str):
        return None
    
    # 处理 "18.8/8.3°C" 格式
    if "/" in temp_str:
        try:
            max_temp, min_temp = temp_str.replace("°C", "").split("/")
            return float(max_temp)
        except:
            return None
    # 处理 "14.1°C" 格式
    elif "°C" in temp_str:
        try:
            return float(temp_str.replace("°C", ""))
        except:
            return None
    return None

def generate_avg_temp_chart():
    """生成平均气温柱状图"""
    # 检查缓存
    current_time = time.time()
    if cache['temp_chart'] and (current_time - cache['last_update'] < CACHE_DURATION):
        return cache['temp_chart']
    
    try:
        df = pd.read_csv(DATA_PATH)
    except FileNotFoundError:
        print(f"未找到数据文件：{DATA_PATH}")
        return None
    
    # 过滤预报数据
    forecast_df = df[df['type'] == 'forecast'].copy()
    
    # 提取最高温度
    forecast_df['max_temp'] = forecast_df['temp'].apply(parse_temp)
    
    # 删除无效数据
    forecast_df = forecast_df.dropna(subset=['max_temp'])
    
    # 计算各城市平均最高气温
    avg_temp = forecast_df.groupby('city')['max_temp'].mean().reset_index()
    avg_temp.columns = ['city', 'avg_max_temp']
    
    # 排序并取前 10
    avg_temp = avg_temp.sort_values('avg_max_temp', ascending=False).head(10)
    
    plt.figure(figsize=(12, 6))
    bars = plt.bar(avg_temp['city'], avg_temp['avg_max_temp'], color="#FF6B6B", alpha=0.8)
    
    # 添加数值标签
    for bar, temp in zip(bars, avg_temp['avg_max_temp']):
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.2, 
                f"{temp:.1f}°C", ha='center', va='bottom', fontsize=10)
    
    plt.title("全国主要城市平均最高气温 TOP10", fontsize=16, pad=20)
    plt.xlabel("城市", fontsize=12)
    plt.ylabel("平均最高气温 (°C)", fontsize=12)
    plt.xticks(rotation=45, ha="right")
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    
    # 保存为 Base64
    buf = io.BytesIO()
    plt.savefig(buf, format="png", dpi=300, bbox_inches="tight")
    buf.seek(0)
    img_base64 = base64.b64encode(buf.read()).decode("utf-8")
    plt.close()
    
    # 保存为文件
    img_path = os.path.join(IMAGES_DIR, "temp_chart.png")
    plt.figure(figsize=(12, 6))
    bars = plt.bar(avg_temp['city'], avg_temp['avg_max_temp'], color="#FF6B6B", alpha=0.8)
    for bar, temp in zip(bars, avg_temp['avg_max_temp']):
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.2, 
                f"{temp:.1f}°C", ha='center', va='bottom', fontsize=10)
    plt.title("全国主要城市平均最高气温 TOP10", fontsize=16, pad=20)
    plt.xlabel("城市", fontsize=12)
    plt.ylabel("平均最高气温 (°C)", fontsize=12)
    plt.xticks(rotation=45, ha="right")
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(img_path, dpi=300, bbox_inches="tight")
    plt.close()
    
    # 更新缓存
    cache['temp_chart'] = img_base64
    cache['last_update'] = current_time
    return img_base64

def generate_weather_dist_chart():
    """生成天气状况分布图"""
    # 检查缓存
    current_time = time.time()
    if cache['dist_chart'] and (current_time - cache['last_update'] < CACHE_DURATION):
        return cache['dist_chart']
    
    try:
        df = pd.read_csv(DATA_PATH)
    except FileNotFoundError:
        print(f"未找到数据文件：{DATA_PATH}")
        return None
    
    # 统计天气状况分布
    weather_counts = df['weather'].value_counts()
    
    # 使用更具区分度的颜色方案
    colors = plt.cm.tab20(range(len(weather_counts)))
    
    plt.figure(figsize=(14, 9))
    
    # 创建饼状图，不显示标签
    wedges, texts, autotexts = plt.pie(
        weather_counts.values, 
        autopct="%1.1f%%", 
        startangle=140, 
        colors=colors,
        wedgeprops={'edgecolor': 'white', 'linewidth': 2},  # 增加扇区间隔
        textprops={'fontsize': 10, 'fontweight': 'bold'}
    )
    
    # 调整自动百分比文本的样式
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_bbox({'boxstyle': 'round', 'facecolor': (0, 0, 0, 0.5), 'edgecolor': 'none', 'pad': 0.5})
    
    # 添加图例
    plt.legend(
        wedges, 
        weather_counts.index, 
        title="天气状况", 
        loc="center left", 
        bbox_to_anchor=(1, 0, 0.5, 1),
        fontsize=11
    )
    
    plt.title("全国天气状况分布", fontsize=18, pad=30, fontweight='bold')
    plt.tight_layout()
    
    buf = io.BytesIO()
    plt.savefig(buf, format="png", dpi=300, bbox_inches="tight")
    buf.seek(0)
    img_base64 = base64.b64encode(buf.read()).decode("utf-8")
    plt.close()
    
    # 保存为文件
    img_path = os.path.join(IMAGES_DIR, "dist_chart.png")
    plt.figure(figsize=(14, 9))
    
    wedges, texts, autotexts = plt.pie(
        weather_counts.values, 
        autopct="%1.1f%%", 
        startangle=140, 
        colors=colors,
        wedgeprops={'edgecolor': 'white', 'linewidth': 2},
        textprops={'fontsize': 10, 'fontweight': 'bold'}
    )
    
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_bbox({'boxstyle': 'round', 'facecolor': (0, 0, 0, 0.5), 'edgecolor': 'none', 'pad': 0.5})
    
    plt.legend(
        wedges, 
        weather_counts.index, 
        title="天气状况", 
        loc="center left", 
        bbox_to_anchor=(1, 0, 0.5, 1),
        fontsize=11
    )
    
    plt.title("全国天气状况分布", fontsize=18, pad=30, fontweight='bold')
    plt.tight_layout()
    plt.savefig(img_path, dpi=300, bbox_inches="tight")
    plt.close()
    
    # 更新缓存
    cache['dist_chart'] = img_base64
    cache['last_update'] = current_time
    return img_base64

def generate_temp_trend_chart():
    """生成气温趋势图"""
    # 检查缓存
    current_time = time.time()
    if cache['trend_chart'] and (current_time - cache['last_update'] < CACHE_DURATION):
        return cache['trend_chart']
    
    try:
        df = pd.read_csv(DATA_PATH)
    except FileNotFoundError:
        print(f"未找到数据文件：{DATA_PATH}")
        return None
    
    # 过滤预报数据
    forecast_df = df[df['type'] == 'forecast'].copy()
    forecast_df['max_temp'] = forecast_df['temp'].apply(parse_temp)
    forecast_df = forecast_df.dropna(subset=['max_temp'])
    
    # 按日期和城市分组趋势
    trend_df = forecast_df.groupby(['forecast_date', 'city'])['max_temp'].mean().reset_index()
    
    # 选取前 5 个城市进行趋势展示
    top5_cities = trend_df['city'].value_counts().head(5).index
    trend_df = trend_df[trend_df['city'].isin(top5_cities)]
    
    plt.figure(figsize=(14, 7))
    for city in top5_cities:
        city_data = trend_df[trend_df['city'] == city]
        plt.plot(city_data['forecast_date'], city_data['max_temp'], 
                marker='o', label=city, linewidth=2)
    
    plt.title("主要城市气温趋势 (未来 7 天)", fontsize=16, pad=20)
    plt.xlabel("日期", fontsize=12)
    plt.ylabel("平均气温 (°C)", fontsize=12)
    plt.legend(loc='best')
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    buf = io.BytesIO()
    plt.savefig(buf, format="png", dpi=300, bbox_inches="tight")
    buf.seek(0)
    img_base64 = base64.b64encode(buf.read()).decode("utf-8")
    plt.close()
    
    # 保存为文件
    img_path = os.path.join(IMAGES_DIR, "trend_chart.png")
    plt.figure(figsize=(14, 7))
    for city in top5_cities:
        city_data = trend_df[trend_df['city'] == city]
        plt.plot(city_data['forecast_date'], city_data['max_temp'], 
                marker='o', label=city, linewidth=2)
    plt.title("主要城市气温趋势 (未来 7 天)", fontsize=16, pad=20)
    plt.xlabel("日期", fontsize=12)
    plt.ylabel("平均气温 (°C)", fontsize=12)
    plt.legend(loc='best')
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(img_path, dpi=300, bbox_inches="tight")
    plt.close()
    
    # 更新缓存
    cache['trend_chart'] = img_base64
    cache['last_update'] = current_time
    return img_base64

def get_weather_data():
    """获取天气数据"""
    current_time = time.time()
    if cache['weather_data'] and (current_time - cache['last_update'] < CACHE_DURATION):
        return cache['weather_data']
    
    try:
        df = pd.read_csv(DATA_PATH)
        data = df.head(50).to_dict('records')
        cache['weather_data'] = data
        cache['last_update'] = current_time
        return data
    except FileNotFoundError:
        return []

def generate_city_dist_chart():
    """生成城市天气状况分布图"""
    # 检查缓存
    current_time = time.time()
    if cache['city_dist_chart'] and (current_time - cache['last_update'] < CACHE_DURATION):
        return cache['city_dist_chart']
    
    try:
        df = pd.read_csv(DATA_PATH)
    except FileNotFoundError:
        print(f"未找到数据文件：{DATA_PATH}")
        return None
    
    # 统计各城市的数据量
    city_counts = df['city'].value_counts()
    
    # 使用更具区分度的颜色方案
    if len(city_counts) <= 20:
        colors = plt.cm.tab20(range(len(city_counts)))
    else:
        colors = plt.cm.tab20b(range(len(city_counts)))
    
    plt.figure(figsize=(14, 9))
    
    # 创建饼状图
    wedges, texts, autotexts = plt.pie(
        city_counts.values, 
        autopct="%1.1f%%", 
        startangle=140, 
        colors=colors,
        wedgeprops={'edgecolor': 'white', 'linewidth': 2},
        textprops={'fontsize': 10, 'fontweight': 'bold'}
    )
    
    # 调整自动百分比文本的样式
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_bbox({'boxstyle': 'round', 'facecolor': (0, 0, 0, 0.5), 'edgecolor': 'none', 'pad': 0.5})
    
    # 添加图例
    plt.legend(
        wedges, 
        city_counts.index, 
        title="城市", 
        loc="center left", 
        bbox_to_anchor=(1, 0, 0.5, 1),
        fontsize=10
    )
    
    plt.title("城市天气数据分布", fontsize=18, pad=30, fontweight='bold')
    plt.tight_layout()
    
    buf = io.BytesIO()
    plt.savefig(buf, format="png", dpi=300, bbox_inches="tight")
    buf.seek(0)
    img_base64 = base64.b64encode(buf.read()).decode("utf-8")
    plt.close()
    
    # 保存为文件
    img_path = os.path.join(IMAGES_DIR, "city_dist_chart.png")
    plt.figure(figsize=(14, 9))
    
    wedges, texts, autotexts = plt.pie(
        city_counts.values, 
        autopct="%1.1f%%", 
        startangle=140, 
        colors=colors,
        wedgeprops={'edgecolor': 'white', 'linewidth': 2},
        textprops={'fontsize': 10, 'fontweight': 'bold'}
    )
    
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_bbox({'boxstyle': 'round', 'facecolor': (0, 0, 0, 0.5), 'edgecolor': 'none', 'pad': 0.5})
    
    plt.legend(
        wedges, 
        city_counts.index, 
        title="城市", 
        loc="center left", 
        bbox_to_anchor=(1, 0, 0.5, 1),
        fontsize=10
    )
    
    plt.title("城市天气数据分布", fontsize=18, pad=30, fontweight='bold')
    plt.tight_layout()
    plt.savefig(img_path, dpi=300, bbox_inches="tight")
    plt.close()
    
    # 更新缓存
    cache['city_dist_chart'] = img_base64
    cache['last_update'] = current_time
    return img_base64

def generate_temp_range_chart():
    """生成温度区间分布图"""
    # 检查缓存
    current_time = time.time()
    if cache['temp_range_chart'] and (current_time - cache['last_update'] < CACHE_DURATION):
        return cache['temp_range_chart']
    
    try:
        df = pd.read_csv(DATA_PATH)
    except FileNotFoundError:
        print(f"未找到数据文件：{DATA_PATH}")
        return None
    
    # 提取温度数据
    df['max_temp'] = df['temp'].apply(parse_temp)
    df = df.dropna(subset=['max_temp'])
    
    # 定义温度区间
    bins = [-10, 0, 10, 20, 30, 40]
    labels = ['-10~0°C', '0~10°C', '10~20°C', '20~30°C', '30~40°C']
    df['temp_range'] = pd.cut(df['max_temp'], bins=bins, labels=labels, include_lowest=True)
    
    # 统计温度区间分布
    temp_counts = df['temp_range'].value_counts().sort_index()
    
    # 使用更具区分度的颜色方案
    colors = plt.cm.tab10(range(len(temp_counts)))
    
    plt.figure(figsize=(14, 9))
    
    # 创建饼状图
    wedges, texts, autotexts = plt.pie(
        temp_counts.values, 
        autopct="%1.1f%%", 
        startangle=140, 
        colors=colors,
        wedgeprops={'edgecolor': 'white', 'linewidth': 2},
        textprops={'fontsize': 10, 'fontweight': 'bold'}
    )
    
    # 调整自动百分比文本的样式
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_bbox({'boxstyle': 'round', 'facecolor': (0, 0, 0, 0.5), 'edgecolor': 'none', 'pad': 0.5})
    
    # 添加图例
    plt.legend(
        wedges, 
        temp_counts.index, 
        title="温度区间", 
        loc="center left", 
        bbox_to_anchor=(1, 0, 0.5, 1),
        fontsize=10
    )
    
    plt.title("温度区间分布", fontsize=18, pad=30, fontweight='bold')
    plt.tight_layout()
    
    buf = io.BytesIO()
    plt.savefig(buf, format="png", dpi=300, bbox_inches="tight")
    buf.seek(0)
    img_base64 = base64.b64encode(buf.read()).decode("utf-8")
    plt.close()
    
    # 保存为文件
    img_path = os.path.join(IMAGES_DIR, "temp_range_chart.png")
    plt.figure(figsize=(14, 9))
    
    wedges, texts, autotexts = plt.pie(
        temp_counts.values, 
        autopct="%1.1f%%", 
        startangle=140, 
        colors=colors,
        wedgeprops={'edgecolor': 'white', 'linewidth': 2},
        textprops={'fontsize': 10, 'fontweight': 'bold'}
    )
    
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_bbox({'boxstyle': 'round', 'facecolor': (0, 0, 0, 0.5), 'edgecolor': 'none', 'pad': 0.5})
    
    plt.legend(
        wedges, 
        temp_counts.index, 
        title="温度区间", 
        loc="center left", 
        bbox_to_anchor=(1, 0, 0.5, 1),
        fontsize=10
    )
    
    plt.title("温度区间分布", fontsize=18, pad=30, fontweight='bold')
    plt.tight_layout()
    plt.savefig(img_path, dpi=300, bbox_inches="tight")
    plt.close()
    
    # 更新缓存
    cache['temp_range_chart'] = img_base64
    cache['last_update'] = current_time
    return img_base64

def get_detail_weather_data():
    """获取详细天气数据"""
    current_time = time.time()
    if cache['detail_weather_data'] and (current_time - cache['last_update'] < CACHE_DURATION):
        return cache['detail_weather_data']
    
    try:
        df = pd.read_csv(DATA_PATH)
        df['max_temp'] = df['temp'].apply(parse_temp)
        
        city_stats = df.groupby('city').agg(
            avg_temp=('max_temp', 'mean'),
            weather=('weather', lambda x: x.mode()[0] if not x.mode().empty else '未知'),
            wind=('wind', lambda x: x.mode()[0] if not x.mode().empty else '未知'),
            count=('city', 'count')
        ).reset_index()
        
        data = city_stats.to_dict('records')
        cache['detail_weather_data'] = data
        cache['last_update'] = current_time
        return data
    except FileNotFoundError:
        return []

@app.route('/')
def index():
    """首页"""
    temp_chart = generate_avg_temp_chart()
    dist_chart = generate_weather_dist_chart()
    trend_chart = generate_temp_trend_chart()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    return render_template('index.html', 
                          temp_chart=temp_chart,
                          dist_chart=dist_chart,
                          trend_chart=trend_chart,
                          timestamp=timestamp)

@app.route('/api/data')
def api_data():
    """API接口：获取天气数据"""
    data = get_weather_data()
    return jsonify(data)

@app.route('/api/refresh', methods=['POST'])
def refresh_all():
    """一键刷新：爬取→HDFS→Hive→图表"""
    import subprocess
    import paramiko
    
    result = {'success': False, 'message': '', 'data_count': 0, 'temp_chart': None, 'dist_chart': None, 'trend_chart': None, 'timestamp': ''}
    
    try:
        # 1. 爬取天气数据
        print("[1/5] 爬取天气数据...")
        crawler_path = os.path.join(PROJECT_ROOT, "src", "python", "weather_crawler.py")
        proc = subprocess.run(['python', crawler_path], capture_output=True, text=True, timeout=120)
        if proc.returncode != 0:
            result['message'] = '爬取失败: ' + proc.stderr
            return jsonify(result)
        print("[1/5] 爬取完成")
        
        # 2. 连接VM并上传到HDFS
        print("[2/5] 连接VM上传HDFS...")
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        key_password = os.environ.get('SSH_KEY_PASSWORD', '')
        if key_password:
            key = paramiko.Ed25519Key.from_private_key_file(
                os.path.join(os.environ['USERPROFILE'], '.ssh', 'id_ed25519'),
                password=key_password
            )
        else:
            key = paramiko.Ed25519Key.from_private_key_file(
                os.path.join(os.environ['USERPROFILE'], '.ssh', 'id_ed25519')
            )
        client.connect('192.168.146.128', 22, 'root', pkey=key, timeout=30)
        
        # 上传本地文件到VM
        sftp = client.open_sftp()
        with open(DATA_PATH, 'rb') as f:
            data = f.read()
        with sftp.file('/root/weather_data.csv', 'wb') as f:
            f.write(data)
        sftp.close()
        
        # 上传到HDFS
        commands = [
            '/opt/hadoop/bin/hdfs dfs -mkdir -p /bigdata/input/weather',
            '/opt/hadoop/bin/hdfs dfs -put /root/weather_data.csv /bigdata/input/weather/'
        ]
        for cmd in commands:
            client.exec_command(cmd)
        print("[2/5] HDFS上传完成")
        
        # 3. 加载到Hive
        print("[3/5] 加载到Hive...")
        cmd = '/opt/hive/bin/hive -e "TRUNCATE TABLE weather_db.weather_raw; LOAD DATA LOCAL INPATH \"/root/weather_data.csv\" INTO TABLE weather_db.weather_raw; SELECT COUNT(*) FROM weather_db.weather_raw;"'
        stdin, stdout, stderr = client.exec_command(cmd)
        output = stdout.read().decode()
        client.close()
        print("[3/5] Hive加载完成")
        
        # 4. 清除缓存并生成图表
        print("[4/5] 生成图表...")
        cache['temp_chart'] = None
        cache['dist_chart'] = None
        cache['trend_chart'] = None
        cache['city_dist_chart'] = None
        cache['temp_range_chart'] = None
        cache['weather_data'] = None
        cache['detail_weather_data'] = None
        cache['last_update'] = time.time()
        
        # 生成新图表
        temp_chart = generate_avg_temp_chart()
        dist_chart = generate_weather_dist_chart()
        trend_chart = generate_temp_trend_chart()
        generate_city_dist_chart()
        generate_temp_range_chart()
        
        # 更新结果
        result['success'] = True
        result['message'] = '数据刷新成功！'
        result['data_count'] = len(get_weather_data())
        result['temp_chart'] = temp_chart
        result['dist_chart'] = dist_chart
        result['trend_chart'] = trend_chart
        result['timestamp'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        print("[5/5] 完成!")
        
    except Exception as e:
        result['message'] = str(e)
        print(f"刷新失败: {e}")
    
    return jsonify(result)

@app.route('/update')
def update_data():
    """更新数据"""
    start_time = time.time()
    try:
        # 清除缓存
        cache['temp_chart'] = None
        cache['dist_chart'] = None
        cache['trend_chart'] = None
        cache['city_dist_chart'] = None
        cache['temp_range_chart'] = None
        cache['weather_data'] = None
        cache['detail_weather_data'] = None
        cache['last_update'] = time.time()
        
        # 重新生成图表
        temp_chart = generate_avg_temp_chart()
        dist_chart = generate_weather_dist_chart()
        trend_chart = generate_temp_trend_chart()
        # 同时生成二级页面的图表，确保缓存被更新
        generate_city_dist_chart()
        generate_temp_range_chart()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # 计算响应时间
        response_time = round(time.time() - start_time, 2)
        
        return jsonify({
            'success': True,
            'temp_chart': temp_chart,
            'dist_chart': dist_chart,
            'trend_chart': trend_chart,
            'timestamp': timestamp,
            'response_time': response_time
        })
    except Exception as e:
        # 计算响应时间
        response_time = round(time.time() - start_time, 2)
        
        return jsonify({
            'success': False,
            'error': str(e),
            'response_time': response_time
        })

@app.route('/detail')
def detail():
    """二级页面"""
    city_dist_chart = generate_city_dist_chart()
    temp_range_chart = generate_temp_range_chart()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    return render_template('detail.html', 
                          city_dist_chart=city_dist_chart,
                          temp_range_chart=temp_range_chart,
                          timestamp=timestamp)

@app.route('/api/detail/data')
def api_detail_data():
    """API接口：获取详细天气数据"""
    data = get_detail_weather_data()
    return jsonify(data)

@app.route('/api/detail/update')
def update_detail_data():
    """更新详细数据"""
    start_time = time.time()
    try:
        # 清除缓存
        cache['city_dist_chart'] = None
        cache['temp_range_chart'] = None
        cache['detail_weather_data'] = None
        cache['last_update'] = time.time()
        
        # 重新生成图表
        city_dist_chart = generate_city_dist_chart()
        temp_range_chart = generate_temp_range_chart()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # 计算响应时间
        response_time = round(time.time() - start_time, 2)
        
        return jsonify({
            'success': True,
            'city_dist_chart': city_dist_chart,
            'temp_range_chart': temp_range_chart,
            'timestamp': timestamp,
            'response_time': response_time
        })
    except Exception as e:
        # 计算响应时间
        response_time = round(time.time() - start_time, 2)
        
        return jsonify({
            'success': False,
            'error': str(e),
            'response_time': response_time
        })

@app.route('/images/<filename>')
def get_image(filename):
    """获取图片"""
    img_path = os.path.join(IMAGES_DIR, filename)
    if os.path.exists(img_path):
        return send_file(img_path, mimetype='image/png')
    else:
        return "图片不存在", 404

if __name__ == '__main__':
    print("启动天气可视化服务...")
    print(f"项目根目录：{PROJECT_ROOT}")
    print(f"数据文件：{DATA_PATH}")
    print("服务运行在 http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)
