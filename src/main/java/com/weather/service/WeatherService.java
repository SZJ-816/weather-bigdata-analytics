package com.weather.service;

import com.weather.utils.HdfsUtils;
import com.weather.utils.HiveUtils;
import com.weather.utils.HiveCliUtils;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import javax.annotation.Resource;
import java.io.BufferedReader;
import java.io.File;
import java.io.InputStreamReader;

@Service
public class WeatherService {

    private static final Logger log = LoggerFactory.getLogger(WeatherService.class);

    @Resource
    private HdfsUtils hdfsUtils;

    @Resource
    private HiveUtils hiveUtils;

    @Resource
    private HiveCliUtils hiveCliUtils;

    @Value("${file.local.weather}")
    private String localWeatherFile;

    @Value("${file.hdfs.weather-dir}")
    private String hdfsWeatherDir;

    @Value("${hdfs.uri}")
    private String hdfsUri;

    @Value("${python.script.path:src/python/weather_crawler.py}")
    private String pythonScriptPath;

    /**
     * 爬取天气数据（调用Python脚本）
     */
    public boolean crawlWeatherData() {
        try {
            log.info("开始爬取天气数据...");
            
            String pythonScript = pythonScriptPath;
            if (!new File(pythonScript).isAbsolute()) {
                pythonScript = System.getProperty("user.dir") + "/" + pythonScript;
            }
            log.info("Python脚本路径: {}", pythonScript);
            
            ProcessBuilder pb = new ProcessBuilder("python", pythonScript);
            pb.redirectErrorStream(true);
            Process process = pb.start();
            
            // 读取输出
            BufferedReader reader = new BufferedReader(new InputStreamReader(process.getInputStream()));
            String line;
            while ((line = reader.readLine()) != null) {
                log.info("Python: " + line);
            }
            
            int exitCode = process.waitFor();
            if (exitCode == 0) {
                log.info("爬取成功");
                return true;
            } else {
                log.error("爬取失败，退出码: " + exitCode);
                return false;
            }
        } catch (Exception e) {
            log.error("爬取天气数据异常", e);
            return false;
        }
    }

    /**
     * 上传到HDFS
     */
    public boolean uploadToHdfs() {
        File localFile = new File(localWeatherFile);
        if (!localFile.exists()) {
            log.error("本地文件不存在: {}", localWeatherFile);
            return false;
        }
        String hdfsDir = hdfsUri + hdfsWeatherDir;
        hdfsUtils.mkdirs(hdfsDir);
        String hdfsPath = hdfsDir + "/weather_data.csv";
        return hdfsUtils.upload(localWeatherFile, hdfsPath);
    }

    /**
     * 加载数据到Hive
     */
    public boolean loadToHive() {
        try {
            log.info("开始加载数据到Hive...");
            
            String sql = "LOAD DATA LOCAL INPATH '" + localWeatherFile + "' INTO TABLE weather_db.weather_raw";
            boolean success = hiveUtils.exec(sql);
            
            if (success) {
                log.info("Hive加载成功");
            } else {
                log.error("Hive加载失败");
            }
            return success;
        } catch (Exception e) {
            log.error("加载数据到Hive异常", e);
            return false;
        }
    }
    
    /**
     * 获取当前数据量
     */
    public int getDataCount() {
        try {
            String sql = "SELECT COUNT(*) FROM weather_db.weather_raw";
            Object result = hiveCliUtils.executeQuery(sql);
            if (result != null) {
                log.info("当前数据量: " + result);
                // 解析返回结果
                return parseCountResult(result);
            }
            return 0;
        } catch (Exception e) {
            log.error("获取数据量失败", e);
            return 0;
        }
    }
    
    private int parseCountResult(Object result) {
        try {
            if (result instanceof com.alibaba.fastjson.JSONArray) {
                com.alibaba.fastjson.JSONArray arr = (com.alibaba.fastjson.JSONArray) result;
                if (arr.size() > 0 && arr.get(0) instanceof com.alibaba.fastjson.JSONObject) {
                    com.alibaba.fastjson.JSONObject obj = arr.getJSONObject(0);
                    return obj.getIntValue("_c0");
                }
            }
        } catch (Exception e) {
            log.warn("解析数据量结果失败", e);
        }
        return 0;
    }

    public boolean initHiveSchema() {
        String createDbSql = "CREATE DATABASE IF NOT EXISTS weather_db";
        if (!hiveUtils.exec(createDbSql)) {
            log.error("创建数据库失败");
            return false;
        }

        String createTableSql = "CREATE TABLE IF NOT EXISTS weather_db.weather_raw (" +
                "city STRING, " +
                "type STRING, " +
                "temp STRING, " +
                "weather STRING, " +
                "wind STRING, " +
                "forecast_date STRING, " +
                "crawl_time STRING" +
                ") ROW FORMAT DELIMITED FIELDS TERMINATED BY ',' STORED AS TEXTFILE TBLPROPERTIES ('skip.header.line.count'='1')";
        if (!hiveUtils.exec(createTableSql)) {
            log.error("创建表失败");
            return false;
        }

        String loadDataSql = "LOAD DATA LOCAL INPATH '" + localWeatherFile + "' " +
                "INTO TABLE weather_db.weather_raw";
        if (!hiveUtils.exec(loadDataSql)) {
            log.error("加载数据失败");
            return false;
        }

        String createViewSql = "CREATE OR REPLACE VIEW weather_db.forecast_view AS " +
                "SELECT city, " +
                "CASE WHEN type = 'current' THEN '今天' ELSE forecast_date END as `date`, " +
                "temp, weather, wind FROM weather_db.weather_raw WHERE type = 'forecast'";
        if (!hiveUtils.exec(createViewSql)) {
            log.error("创建视图失败");
            return false;
        }

        log.info("Hive schema 初始化成功");
        return true;
    }

    public Object getAvgTempAnalysis() {
        String sql = "SELECT city, " +
                "AVG(CAST(SPLIT(temp, '/')[0] AS DOUBLE)) as avg_max_temp, " +
                "AVG(CAST(SPLIT(temp, '/')[1] AS DOUBLE)) as avg_min_temp, " +
                "COUNT(*) as days " +
                "FROM weather_db.forecast_view " +
                "GROUP BY city";
        return hiveCliUtils.executeQuery(sql);
    }

    public Object getExtremeWeather() {
        String sql = "SELECT city, date, temp, weather, wind " +
                "FROM weather_db.forecast_view " +
                "WHERE CAST(SPLIT(temp, '/')[0] AS DOUBLE) >= 35";
        return hiveCliUtils.executeQuery(sql);
    }

    public Object getFullAnalysis() {
        String sql = "SELECT weather, COUNT(*) as count " +
                "FROM weather_db.forecast_view " +
                "GROUP BY weather";
        return hiveCliUtils.executeQuery(sql);
    }
}