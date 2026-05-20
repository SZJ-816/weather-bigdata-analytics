# 全国天气大数据分析平台

基于 Python, HDFS, Hive, Spark, Spring Boot, Flask 的全流程大数据分析与可视化平台。

## 🚀 技术栈

| 模块 | 技术 | 版本 |
| :--- | :--- | :--- |
| **数据采集** | Python (requests, pandas, matplotlib) | 3.8+ |
| **版本控制** | Git | 2.29+ |
| **数据存储** | HDFS (Hadoop) | 3.3.4 |
| **数据仓库** | Hive | 3.1.3 |
| **离线计算** | Spark | 3.3.4 |
| **应用服务** | Spring Boot | 2.7.18 |
| **可视化** | Flask + Matplotlib | - |

## 📋 项目功能

1. **数据爬取**：使用 Open-Meteo API 爬取全国 15+ 主要城市实时天气及 7 天预报。
2. **HDFS 存储**：将原始 CSV 数据上传至 HDFS `/bigdata/input/weather`。
3. **Hive 数仓**：构建 `weather_db` 数据库，创建外部表和视图。
4. **Spark 分析**：
   - 各城市平均最高气温统计
   - 极端高温预警 (>=35°C)
   - 天气状况分布分析
5. **可视化展示**：生成气温趋势图、天气分布图，Web 实时展示。

## 🛠️ 快速开始

### 1. 环境准备

```bash
# Python 依赖
pip install requests pandas matplotlib numpy flask

# 配置 Git
git config --global user.name "user"
git config --global user.email "email"
```

### 2. 数据爬取

```bash
cd D:\workspace\short-video-analyzer
python src/python/weather_crawler.py
```

### 3. 启动 Spring Boot 服务

```bash
mvn spring-boot:run
```

### 4. 上传数据到 HDFS

访问接口或执行：
```bash
curl http://localhost:8080/weather/upload
```

### 5. 初始化 Hive 库表

```bash
curl http://localhost:8080/weather/init-schema
```

### 6. Spark 分析

```bash
spark-submit \
  --master local[*] \
  --class com.weather.spark.WeatherAnalysis \
  --conf spark.sql.hive.metastore.version=3.1.3 \
  --conf hive.metastore.uris=thrift://192.168.146.128:9083 \
  target/weather-analytics-1.0.0-spark.jar
```

### 7. 启动可视化 Web 服务

```bash
cd D:\workspace\short-video-analyzer
python src/python/app.py
# 访问 http://localhost:5000
```

### 8. 生成静态可视化报告

```bash
python src/python/visualize_weather.py
# 打开 visual_results/weather_report.html
```

## 📊 API 接口

| 接口 | 方法 | 说明 |
| :--- | :--- | :--- |
| `/weather/upload` | GET | 上传天气数据到 HDFS |
| `/weather/init-schema` | GET | 初始化 Hive 库表 |
| `/weather/avg-temp` | GET | 查询平均气温分析 |
| `/weather/extreme` | GET | 查询极端天气 |
| `/weather/full-analysis` | GET | 执行完整分析流程 |

## 📁 项目结构

```
short-video-analyzer/
├── data/                     # 本地数据目录
│   └── weather_data.csv      # 爬取的天气数据
├── src/
│   ├── python/               # Python 脚本
│   │   ├── templates/        # Flask 模板
│   │   │   └── index.html    # 可视化 Web 界面
│   │   ├── app.py             # Flask 应用主文件
│   │   ├── weather_crawler.py    # 数据爬取
│   │   └── visualize_weather.py  # 可视化生成
│   ├── java/com/weather/     # Java 源码
│   │   ├── config/           # 配置类 (HdfsConfig, HiveConfig)
│   │   ├── service/          # 业务服务 (HdfsService, HiveService)
│   │   ├── controller/       # REST 接口 (WeatherController)
│   │   ├── utils/            # 工具类 (HdfsUtils, HiveUtils, HiveCliUtils)
│   │   └── spark/            # Spark 分析 (WeatherAnalysis)
│   └── main/resources/
│       ├── application.yml   # 配置文件
│       ├── core-site.xml     # Hadoop 配置
│       └── hdfs-site.xml     # HDFS 配置
├── visual_results/           # 可视化输出
│   ├── weather_report.html   # 静态可视化报告
│   ├── temp_chart.png        # 平均气温图表
│   ├── dist_chart.png        # 天气分布图表
│   └── trend_chart.png       # 气温趋势图表
├── pom.xml                   # Maven 配置
└── README.md                 # 项目文档
```

## 🔧 注意事项

1. **网络配置**：确保 Windows 与 Linux 服务器 (192.168.146.128) 网络互通。
2. **Hadoop 环境**：Windows 需配置 `HADOOP_HOME` 和 `winutils.exe`。
3. **字体配置**：Matplotlib 需安装 `SimHei` 字体以支持中文显示。
4. **权限问题**：HDFS 操作需确保当前用户有写权限。

## 📝 版本历史

- **v1.0.0** (2026-03-27): 初始版本，重构为天气分析项目
  - 替换数据源为 Open-Meteo API
  - 实现完整的数据流 (Python -> HDFS -> Hive -> Spark -> Flask)
  - 优化依赖配置，解决类加载冲突


