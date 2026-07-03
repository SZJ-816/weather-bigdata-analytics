package com.weather.service;

import com.weather.utils.HdfsUtils;
import com.weather.utils.HiveCliUtils;
import org.springframework.stereotype.Service;

import java.util.HashMap;
import java.util.Map;

@Service
public class WeatherService {
    
    private final HdfsUtils hdfsUtils;
    
    public WeatherService() {
        this.hdfsUtils = new HdfsUtils();
    }
    
    public Map<String, Object> uploadData(String localPath, String hdfsPath) {
        Map<String, Object> result = new HashMap<>();
        try {
            // 确保目录存在
            hdfsUtils.mkdirs("/bigdata/input/weather");
            
            // 上传文件
            boolean success = hdfsUtils.uploadFile(localPath, hdfsPath);
            
            result.put("success", success);
            result.put("message", success ? "数据上传成功" : "数据上传失败");
            result.put("hdfsPath", hdfsPath);
        } catch (Exception e) {
            result.put("success", false);
            result.put("message", "上传异常: " + e.getMessage());
        }
        return result;
    }
    
    public Map<String, Object> initSchema() {
        Map<String, Object> result = new HashMap<>();
        try {
            boolean success = HiveCliUtils.initSchema();
            result.put("success", success);
            result.put("message", success ? "库表初始化成功" : "库表初始化失败");
        } catch (Exception e) {
            result.put("success", false);
            result.put("message", "初始化异常: " + e.getMessage());
        }
        return result;
    }
    
    public Map<String, Object> getAvgTemp() {
        Map<String, Object> result = new HashMap<>();
        try {
            String sql = """
                SELECT city, 
                       COUNT(*) as cnt,
                       AVG(SPLIT(temp, '°')[0]) as avg_temp
                FROM weather_db.weather_info
                WHERE type = 'current'
                GROUP BY city
                ORDER BY avg_temp DESC
                LIMIT 20
                """;
            
            String output = HiveCliUtils.execute(sql);
            result.put("success", true);
            result.put("data", output);
        } catch (Exception e) {
            result.put("success", false);
            result.put("message", e.getMessage());
        }
        return result;
    }
    
    public Map<String, Object> getExtremeWeather() {
        Map<String, Object> result = new HashMap<>();
        try {
            String sql = """
                SELECT city, temp, weather, forecast_date
                FROM weather_db.weather_info
                WHERE CAST(SPLIT(temp, '°')[0] AS DOUBLE) >= 35
                ORDER BY CAST(SPLIT(temp, '°')[0] AS DOUBLE) DESC
                """;
            
            String output = HiveCliUtils.execute(sql);
            result.put("success", true);
            result.put("data", output);
        } catch (Exception e) {
            result.put("success", false);
            result.put("message", e.getMessage());
        }
        return result;
    }
}