package com.weather.spark;

import org.apache.spark.SparkConf;
import org.apache.spark.sql.Dataset;
import org.apache.spark.sql.Row;
import org.apache.spark.sql.SparkSession;

public class WeatherAnalysis {
    
    public static void main(String[] args) {
        System.out.println("========== 天气大数据分析任务启动 ==========");
        
        SparkConf conf = new SparkConf()
                .setAppName("WeatherAnalysis")
                .setMaster("spark://192.168.146.128:7077")
                .set("spark.sql.hive.metastore.version", "3.1.3")
                .set("spark.sql.hive.metastore.uris", "thrift://192.168.146.128:9083")
                .set("hive.metastore.warehouse.dir", "/user/hive/warehouse");
        
        SparkSession spark = SparkSession.builder()
                .config(conf)
                .enableHiveSupport()
                .getOrCreate();
        
        try {
            System.out.println("1. 读取天气数据...");
            Dataset<Row> df = spark.sql("SELECT * FROM weather_db.weather_info");
            df.show(10);
            long totalCount = df.count();
            System.out.println("总记录数: " + totalCount);
            
            System.out.println("2. 各城市平均气温统计...");
            Dataset<Row> avgTemp = spark.sql("""
                SELECT city,
                       COUNT(*) as cnt,
                       AVG(CAST(SPLIT(temp, '°')[0] AS DOUBLE)) as avg_temp
                FROM weather_db.weather_info
                WHERE type = 'current'
                GROUP BY city
                ORDER BY avg_temp DESC
            """);
            avgTemp.show();
            
            System.out.println("3. 极端高温预警 (>=35°C)...");
            Dataset<Row> extreme = spark.sql("""
                SELECT city, temp, weather, forecast_date
                FROM weather_db.weather_info
                WHERE CAST(SPLIT(temp, '°')[0] AS DOUBLE) >= 35
                ORDER BY CAST(SPLIT(temp, '°')[0] AS DOUBLE) DESC
            """);
            extreme.show();
            
            System.out.println("4. 天气类型分布...");
            Dataset<Row> weatherDist = spark.sql("""
                SELECT weather, COUNT(*) as cnt
                FROM weather_db.weather_info
                GROUP BY weather
                ORDER BY cnt DESC
            """);
            weatherDist.show();
            
            System.out.println("5. 保存分析结果...");
            avgTemp.coalesce(1).write().mode("overwrite").csv("/bigdata/output/avg_temp");
            extreme.coalesce(1).write().mode("overwrite").csv("/bigdata/output/extreme_weather");
            weatherDist.coalesce(1).write().mode("overwrite").csv("/bigdata/output/weather_distribution");
            
            System.out.println("========== 分析任务完成 ==========");
            
        } catch (Exception e) {
            System.err.println("分析失败: " + e.getMessage());
            e.printStackTrace();
        } finally {
            spark.close();
        }
    }
}