# -*- coding: utf-8 -*-
"""
天气数据可视化脚本
生成气温趋势图、极端天气分布图
"""
import pandas as pd
import matplotlib.pyplot as plt
import base64
import io
import os
import sys
import warnings

# 设置控制台输出编码
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

warnings.filterwarnings("ignore")

# 配置中文字体 (Windows: SimHei, Mac: Heiti TC)
plt.rcParams["font.family"] = "SimHei"
plt.rcParams["axes.unicode_minus"] = False
plt.style.use("ggplot")

def parse_temp(temp_str):
    """解析温度字符串，提取最高温度"""
    if pd.isna(temp_str) or not isinstance(temp_str, str):
        return None
    
    # 处理 "18.8/8.3°C" 格式
    if "/" in temp_str:
        try:
            _, max_temp = temp_str.replace("°C", "").split("/")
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

def generate_avg_temp_chart(csv_path):
    """
    生成平均气温柱状图
    基于真实数据计算各城市平均最高气温
    """
    try:
        df = pd.read_csv(csv_path)
    except FileNotFoundError:
        print(f"未找到数据文件：{csv_path}")
        print("请先运行数据爬虫：python weather_crawler.py")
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
    return img_base64

def generate_weather_dist_chart(csv_path):
    """生成天气状况分布图"""
    try:
        df = pd.read_csv(csv_path)
    except FileNotFoundError:
        print(f"未找到数据文件：{csv_path}")
        return None
    
    # 统计天气状况分布
    weather_counts = df['weather'].value_counts()
    
    plt.figure(figsize=(10, 6))
    colors = plt.cm.Set3(range(len(weather_counts)))
    plt.pie(weather_counts.values, labels=weather_counts.index, 
           autopct="%1.1f%%", startangle=140, colors=colors)
    plt.title("全国天气状况分布", fontsize=16, pad=20)
    plt.tight_layout()
    
    buf = io.BytesIO()
    plt.savefig(buf, format="png", dpi=300, bbox_inches="tight")
    buf.seek(0)
    img_base64 = base64.b64encode(buf.read()).decode("utf-8")
    plt.close()
    return img_base64

def generate_temp_trend_chart(csv_path):
    """生成气温趋势图"""
    try:
        df = pd.read_csv(csv_path)
    except FileNotFoundError:
        print(f"未找到数据文件：{csv_path}")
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
    return img_base64

if __name__ == "__main__":
    print("生成天气可视化图表...")
    
    # 获取脚本所在目录和项目名称
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(os.path.dirname(script_dir))
    data_path = os.path.join(project_root, "data", "weather_data.csv")
    output_dir = os.path.join(project_root, "visual_results")
    
    print(f"项目根目录：{project_root}")
    print(f"数据文件：{data_path}")
    
    # 生成图表
    temp_chart = generate_avg_temp_chart(data_path)
    if temp_chart:
        dist_chart = generate_weather_dist_chart(data_path)
        trend_chart = generate_temp_trend_chart(data_path)
        
        # 保存为 HTML
        html_content = f"""<!DOCTYPE html>
<html>
<head>
    <title>全国天气大数据分析</title>
    <style>
        body {{ font-family: Arial, sans-serif; text-align: center; padding: 20px; background: #f5f5f5; }}
        h1 {{ color: #333; margin-bottom: 30px; }}
        h2 {{ color: #555; margin-top: 40px; }}
        img {{ max-width: 800px; margin: 20px 0; box-shadow: 0 4px 8px rgba(0,0,0,0.1); border-radius: 8px; }}
        .report {{ background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); max-width: 1000px; margin: 0 auto; }}
    </style>
</head>
<body>
    <div class="report">
        <h1>全国天气大数据分析结果</h1>
        <h2>平均最高气温 TOP10</h2>
        <img src="data:image/png;base64,{temp_chart}" />
        {f'<h2>天气状况分布</h2><img src="data:image/png;base64,{dist_chart}" />' if dist_chart else ''}
        {f'<h2>气温趋势图</h2><img src="data:image/png;base64,{trend_chart}" />' if trend_chart else ''}
        <p style="margin-top: 40px; color: #888;">数据更新时间：2026-03-27</p>
    </div>
</body>
</html>"""
        
        os.makedirs(output_dir, exist_ok=True)
        output_file = os.path.join(output_dir, "weather_report.html")
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(html_content)
        
        print(f"可视化报告已生成：{output_file}")
        print("请在浏览器中打开该文件查看完整报告")
    else:
        print("无法生成报告，请检查数据文件")
