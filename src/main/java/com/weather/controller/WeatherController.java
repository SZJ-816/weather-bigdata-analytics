package com.weather.controller;

import com.weather.service.WeatherService;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

@RestController
@RequestMapping("/weather")
@CrossOrigin(origins = "*")
public class WeatherController {
    
    private final WeatherService weatherService;
    
    public WeatherController() {
        this.weatherService = new WeatherService();
    }
    
    @GetMapping("/upload")
    public Map<String, Object> uploadData() {
        String localPath = "/root/weather-bigdata/src/data/weather_data.csv";
        String hdfsPath = "/bigdata/input/weather/weather_data.csv";
        return weatherService.uploadData(localPath, hdfsPath);
    }
    
    @GetMapping("/init-schema")
    public Map<String, Object> initSchema() {
        return weatherService.initSchema();
    }
    
    @GetMapping("/avg-temp")
    public Map<String, Object> getAvgTemp() {
        return weatherService.getAvgTemp();
    }
    
    @GetMapping("/extreme")
    public Map<String, Object> getExtremeWeather() {
        return weatherService.getExtremeWeather();
    }
    
    @GetMapping("/full-analysis")
    public Map<String, Object> fullAnalysis() {
        String localPath = "/root/weather-bigdata/src/data/weather_data.csv";
        String hdfsPath = "/bigdata/input/weather/weather_data.csv";
        
        Map<String, Object> result = new java.util.HashMap<>();
        
        // 1. 上传数据
        Map<String, Object> uploadResult = weatherService.uploadData(localPath, hdfsPath);
        result.put("upload", uploadResult);
        
        // 2. 初始化库表
        Map<String, Object> schemaResult = weatherService.initSchema();
        result.put("schema", schemaResult);
        
        // 3. 查询平均气温
        Map<String, Object> avgTempResult = weatherService.getAvgTemp();
        result.put("avgTemp", avgTempResult);
        
        return result;
    }
    
    @GetMapping("/health")
    public Map<String, Object> health() {
        Map<String, Object> result = new java.util.HashMap<>();
        result.put("status", "ok");
        result.put("service", "weather-analytics");
        return result;
    }
}