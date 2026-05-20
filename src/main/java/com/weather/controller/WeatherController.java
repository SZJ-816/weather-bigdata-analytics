package com.weather.controller;

import com.weather.service.WeatherService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import javax.annotation.Resource;
import java.util.HashMap;
import java.util.Map;

@RestController
@RequestMapping("/weather")
public class WeatherController {

    private static final Logger log = LoggerFactory.getLogger(WeatherController.class);

    @Resource
    private WeatherService weatherService;

    /**
     * 一键刷新全部数据：爬取→HDFS→Hive
     */
    @PostMapping("/refresh")
    public ResponseEntity<Map<String, Object>> refreshAll() {
        log.info("========== 开始一键刷新 ==========");
        Map<String, Object> result = new HashMap<>();
        
        try {
            // 1. 爬取天气数据
            log.info("[1/4] 爬取天气数据...");
            boolean crawlSuccess = weatherService.crawlWeatherData();
            if (!crawlSuccess) {
                result.put("success", false);
                result.put("message", "爬取天气数据失败");
                return ResponseEntity.status(500).body(result);
            }
            log.info("[1/4] 爬取成功");
            
            // 2. 上传到HDFS
            log.info("[2/4] 上传到HDFS...");
            boolean uploadSuccess = weatherService.uploadToHdfs();
            if (!uploadSuccess) {
                result.put("success", false);
                result.put("message", "上传HDFS失败");
                return ResponseEntity.status(500).body(result);
            }
            log.info("[2/4] HDFS上传成功");
            
            // 3. 加载到Hive
            log.info("[3/4] 加载到Hive...");
            boolean loadSuccess = weatherService.loadToHive();
            if (!loadSuccess) {
                result.put("success", false);
                result.put("message", "加载Hive失败");
                return ResponseEntity.status(500).body(result);
            }
            log.info("[3/4] Hive加载成功");
            
            // 4. 获取数据量
            log.info("[4/4] 获取数据统计...");
            int count = weatherService.getDataCount();
            
            log.info("========== 一键刷新完成 ==========");
            result.put("success", true);
            result.put("message", "数据刷新成功！");
            result.put("dataCount", count);
            return ResponseEntity.ok(result);
            
        } catch (Exception e) {
            log.error("一键刷新失败", e);
            result.put("success", false);
            result.put("message", "刷新异常: " + e.getMessage());
            return ResponseEntity.status(500).body(result);
        }
    }

    @PostMapping("/upload")
    public ResponseEntity<Map<String, Object>> uploadToHdfs() {
        try {
            boolean success = weatherService.uploadToHdfs();
            Map<String, Object> result = new HashMap<>();
            result.put("success", success);
            result.put("message", success ? "数据上传成功" : "数据上传失败");
            return ResponseEntity.ok(result);
        } catch (Exception e) {
            log.error("上传失败", e);
            Map<String, Object> result = new HashMap<>();
            result.put("success", false);
            result.put("message", "上传异常: " + e.getMessage());
            return ResponseEntity.status(500).body(result);
        }
    }

    @PostMapping("/init-schema")
    public ResponseEntity<Map<String, Object>> initSchema() {
        try {
            boolean success = weatherService.initHiveSchema();
            Map<String, Object> result = new HashMap<>();
            result.put("success", success);
            result.put("message", success ? "Schema初始化成功" : "Schema初始化失败");
            return ResponseEntity.ok(result);
        } catch (Exception e) {
            log.error("Schema初始化失败", e);
            Map<String, Object> result = new HashMap<>();
            result.put("success", false);
            result.put("message", "Schema初始化异常: " + e.getMessage());
            return ResponseEntity.status(500).body(result);
        }
    }

    @GetMapping("/avg-temp")
    public ResponseEntity<Map<String, Object>> getAvgTemp() {
        try {
            Object data = weatherService.getAvgTempAnalysis();
            Map<String, Object> result = new HashMap<>();
            result.put("success", true);
            result.put("data", data);
            return ResponseEntity.ok(result);
        } catch (Exception e) {
            log.error("查询平均气温失败", e);
            Map<String, Object> result = new HashMap<>();
            result.put("success", false);
            result.put("message", "查询异常: " + e.getMessage());
            return ResponseEntity.status(500).body(result);
        }
    }

    @GetMapping("/extreme")
    public ResponseEntity<Map<String, Object>> getExtremeWeather() {
        try {
            Object data = weatherService.getExtremeWeather();
            Map<String, Object> result = new HashMap<>();
            result.put("success", true);
            result.put("data", data);
            return ResponseEntity.ok(result);
        } catch (Exception e) {
            log.error("查询极端天气失败", e);
            Map<String, Object> result = new HashMap<>();
            result.put("success", false);
            result.put("message", "查询异常: " + e.getMessage());
            return ResponseEntity.status(500).body(result);
        }
    }

    @GetMapping("/full-analysis")
    public ResponseEntity<Map<String, Object>> getFullAnalysis() {
        try {
            Object data = weatherService.getFullAnalysis();
            Map<String, Object> result = new HashMap<>();
            result.put("success", true);
            result.put("data", data);
            return ResponseEntity.ok(result);
        } catch (Exception e) {
            log.error("完整分析失败", e);
            Map<String, Object> result = new HashMap<>();
            result.put("success", false);
            result.put("message", "分析异常: " + e.getMessage());
            return ResponseEntity.status(500).body(result);
        }
    }
    
    /**
     * 获取当前数据量
     */
    @GetMapping("/stats")
    public ResponseEntity<Map<String, Object>> getStats() {
        try {
            int count = weatherService.getDataCount();
            Map<String, Object> result = new HashMap<>();
            result.put("success", true);
            result.put("dataCount", count);
            return ResponseEntity.ok(result);
        } catch (Exception e) {
            Map<String, Object> result = new HashMap<>();
            result.put("success", false);
            result.put("message", e.getMessage());
            return ResponseEntity.status(500).body(result);
        }
    }
}