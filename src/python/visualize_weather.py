# -*- coding: utf-8 -*-
"""
静态可视化报告生成脚本
"""
import os
import pandas as pd
import matplotlib.pyplot as plt

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../data")
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "visual_results")

def load_data():
    data_file = os.path.join(DATA_DIR, "weather_data.csv")
    if os.path.exists(data_file):
        return pd.read_csv(data_file)
    return None

def generate_charts(df):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # 1. 气温统计图
    df['temp_num'] = df['temp'].str.replace('°C', '').str.split('/').str[0].astype(float)
    current = df[df['type'] == 'current'].sort_values('temp_num', ascending=False)
    
    fig, ax = plt.subplots(figsize=(14, 8))
    colors = ['#ff6b6b' if t >= 30 else '#4ecdc4' if t >= 20 else '#45b7d1' for t in current['temp_num']]
    bars = ax.barh(current['city'], current['temp_num'], color=colors)
    ax.set_xlabel('Temperature (°C)', fontsize=12)
    ax.set_title('各城市当前气温统计', fontsize=16, fontweight='bold')
    ax.invert_yaxis()
    
    # 添加数值标签
    for bar, temp in zip(bars, current['temp_num']):
        ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2, 
                f'{temp}°C', va='center', fontsize=10)
    
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'temp_chart.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("生成图表: temp_chart.png")
    
    # 2. 天气分布图
    weather_dist = df[df['type'] == 'current']['weather'].value_counts()
    
    fig, ax = plt.subplots(figsize=(10, 8))
    colors_pie = ['#ff6b6b', '#4ecdc4', '#45b7d1', '#96ceb4', '#ffeaa7', '#dfe6e9', '#a29bfe']
    wedges, texts, autotexts = ax.pie(weather_dist.values, labels=weather_dist.index, 
                                       autopct='%1.1f%%', startangle=90,
                                       colors=colors_pie[:len(weather_dist)])
    ax.set_title('天气类型分布', fontsize=16, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'dist_chart.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("生成图表: dist_chart.png")
    
    # 3. 气温趋势图 (预报)
    forecast = df[df['type'] == 'forecast']
    if not forecast.empty and 'forecast_date' in forecast.columns:
        cities = ['北京', '上海', '广州', '深圳', '成都']
        
        fig, ax = plt.subplots(figsize=(14, 6))
        for city in cities:
            city_data = forecast[forecast['city'] == city].head(7)
            if not city_data.empty:
                ax.plot(city_data['forecast_date'], city_data['temp_num'], 
                       marker='o', linewidth=2, label=city)
        
        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel('Temperature (°C)', fontsize=12)
        ax.set_title('主要城市7天天气预报', fontsize=16, fontweight='bold')
        ax.legend()
        ax.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        
        plt.tight_layout()
        plt.savefig(os.path.join(OUTPUT_DIR, 'trend_chart.png'), dpi=150, bbox_inches='tight')
        plt.close()
        print("生成图表: trend_chart.png")

def generate_html_report(df):
    current = df[df['type'] == 'current'].copy()
    current['temp_num'] = current['temp'].str.replace('°C', '').str.split('/').str[0].astype(float)
    
    avg_temp = current.groupby('city')['temp_num'].mean().sort_values(ascending=False)
    weather_dist = df['weather'].value_counts()
    
    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>全国天气数据分析报告</title>
    <style>
        body {{ font-family: "Microsoft YaHei", Arial, sans-serif; margin: 0; padding: 20px; background: #f5f7fa; }}
        .container {{ max-width: 1200px; margin: 0 auto; }}
        h1 {{ text-align: center; color: #0066cc; }}
        h2 {{ color: #333; border-left: 4px solid #0066cc; padding-left: 10px; }}
        .card {{ background: white; padding: 20px; margin: 20px 0; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
        table {{ width: 100%; border-collapse: collapse; }}
        th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #eee; }}
        th {{ background: #f8f9fa; }}
        .charts {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }}
        .chart img {{ width: 100%; border-radius: 8px; }}
        .stat {{ display: inline-block; background: #0066cc; color: white; padding: 15px 25px; border-radius: 8px; margin: 5px; text-align: center; }}
        .stat .num {{ font-size: 24px; font-weight: bold; }}
        .stat .label {{ font-size: 14px; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🌤️ 全国天气数据分析报告</h1>
        <p style="text-align:center; color:#666;">生成时间: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        
        <div class="card">
            <div class="stat">
                <div class="num">{len(current)}</div>
                <div class="label">监测城市</div>
            </div>
            <div class="stat">
                <div class="num">{len(df)}</div>
                <div class="label">数据记录</div>
            </div>
            <div class="stat">
                <div class="num">{avg_temp.max():.1f}°C</div>
                <div class="label">最高气温</div>
            </div>
            <div class="stat">
                <div class="num">{avg_temp.min():.1f}°C</div>
                <div class="label">最低气温</div>
            </div>
        </div>
        
        <div class="card">
            <h2>📊 各城市平均气温</h2>
            <table>
                <tr><th>城市</th><th>平均气温</th></tr>
                {''.join(f"<tr><td>{city}</td><td><strong>{temp:.1f}°C</strong></td></tr>" for city, temp in avg_temp.items())}
            </table>
        </div>
        
        <div class="card">
            <h2>📈 数据可视化图表</h2>
            <div class="charts">
                <div class="chart"><img src="temp_chart.png" alt="气温统计"></div>
                <div class="chart"><img src="dist_chart.png" alt="天气分布"></div>
            </div>
        </div>
    </div>
</body>
</html>"""
    
    report_file = os.path.join(OUTPUT_DIR, 'weather_report.html')
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"生成报告: {report_file}")

def main():
    print("=" * 50)
    print("  天气数据可视化报告生成")
    print("=" * 50)
    
    df = load_data()
    if df is None:
        print("错误: 数据文件不存在，请先运行爬虫")
        return
    
    print(f"加载数据: {len(df)} 条记录")
    
    generate_charts(df)
    generate_html_report(df)
    
    print("\n完成! 打开 visual_results/weather_report.html 查看报告")

if __name__ == "__main__":
    main()