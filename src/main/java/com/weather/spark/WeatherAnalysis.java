package com.weather.spark;

import org.apache.spark.sql.*;
import org.apache.spark.sql.expressions.Window;
import org.apache.spark.sql.types.*;
import static org.apache.spark.sql.functions.*;

public class WeatherAnalysis {
    public static void main(String[] args) throws Exception {
        System.out.println("Starting Weather Analysis...");
        
        SparkSession spark = SparkSession.builder()
                .appName("WeatherAnalytics")
                .master("local[*]")
                .enableHiveSupport()
                .config("hive.metastore.uris", "thrift://192.168.146.128:9083")
                .getOrCreate();
        
        System.out.println("Spark Session created successfully.");
        
        // 读取视图 forecast_view
        System.out.println("Reading forecast_view from Hive...");
        Dataset<Row> df = spark.sql("SELECT city, CAST(split(temp, '/')[0] AS DOUBLE) AS max_temp, " +
                "CAST(split(temp, '/')[1] AS DOUBLE) AS min_temp, weather, wind, date FROM weather_db.forecast_view");
        
        System.out.println("Data loaded successfully. Number of rows: " + df.count());
        df.show(5);
        
        // 定义HDFS输出路径
        String hdfsOutputPath = "/bigdata/output";
        
        // 确保输出目录存在
        System.out.println("Creating HDFS output directory if not exists...");
        Runtime.getRuntime().exec("hdfs dfs -mkdir -p " + hdfsOutputPath);
        
        // 日均最高气温
        System.out.println("Calculating daily aggregate statistics...");
        Dataset<Row> dailyAgg = df.groupBy(col("city"))
                .agg(avg(col("max_temp")).alias("avg_max_temp"),
                     avg(col("min_temp")).alias("avg_min_temp"),
                     avg(col("max_temp").plus(col("min_temp")).divide(2)).alias("avg_temp"),
                     max(col("max_temp")).alias("max_temp"),
                     min(col("min_temp")).alias("min_temp"),
                     count(lit(1)).alias("records"));
        
        System.out.println("Daily aggregate calculated. Writing to HDFS...");
        String dailyAggPath = hdfsOutputPath + "/daily_agg";
        System.out.println("Writing daily aggregate to: " + dailyAggPath);
        dailyAgg.write().mode(SaveMode.Overwrite).csv(dailyAggPath);
        System.out.println("Daily aggregate written successfully.");
        
        // 极端高温（>=35）
        System.out.println("Calculating extreme high temperatures...");
        Dataset<Row> extreme = df.filter(col("max_temp").geq(35))
                .select(col("city"), col("date"), col("max_temp"));
        
        System.out.println("Extreme high temperatures calculated. Number of records: " + extreme.count());
        extreme.show(5);
        String extremePath = hdfsOutputPath + "/extreme_high";
        System.out.println("Writing extreme high temperatures to: " + extremePath);
        extreme.write().mode(SaveMode.Overwrite).csv(extremePath);
        System.out.println("Extreme high temperatures written successfully.");
        
        // 天气分布统计
        System.out.println("Calculating weather distribution...");
        Dataset<Row> dist = df.groupBy(col("weather")).count().alias("cnt");
        
        System.out.println("Weather distribution calculated. Writing to HDFS...");
        String distPath = hdfsOutputPath + "/weather_distribution";
        System.out.println("Writing weather distribution to: " + distPath);
        dist.write().mode(SaveMode.Overwrite).csv(distPath);
        System.out.println("Weather distribution written successfully.");
        
        // 显示所有结果
        System.out.println("\n=== Daily Aggregate Results ===");
        dailyAgg.show();
        
        System.out.println("\n=== Extreme High Temperature Results ===");
        extreme.show();
        
        System.out.println("\n=== Weather Distribution Results ===");
        dist.show();
        
        // 检查HDFS输出
        System.out.println("\n=== Checking HDFS Output ===");
        Runtime.getRuntime().exec("hdfs dfs -ls -R " + hdfsOutputPath);
        
        spark.stop();
        System.out.println("Weather Analysis completed successfully!");
    }
}
