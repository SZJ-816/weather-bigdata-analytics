package com.weather.utils;

import java.io.BufferedReader;
import java.io.InputStreamReader;

public class HiveCliUtils {
    
    private static final String HIVE_HOME = "/opt/hive";
    private static final String HIVE_CMD = HIVE_HOME + "/bin/hive";
    
    public static String execute(String sql) {
        try {
            ProcessBuilder pb = new ProcessBuilder(HIVE_CMD, "-e", sql);
            pb.redirectErrorStream(true);
            Process p = pb.start();
            
            BufferedReader reader = new BufferedReader(new InputStreamReader(p.getInputStream()));
            StringBuilder result = new StringBuilder();
            String line;
            while ((line = reader.readLine()) != null) {
                result.append(line).append("\n");
            }
            
            int exitCode = p.waitFor();
            if (exitCode != 0) {
                return "Error: exit code " + exitCode;
            }
            return result.toString();
        } catch (Exception e) {
            return "Error: " + e.getMessage();
        }
    }
    
    public static boolean initSchema() {
        String createDb = "CREATE DATABASE IF NOT EXISTS weather_db";
        String createTable = """
            CREATE TABLE IF NOT EXISTS weather_db.weather_info (
                city STRING,
                type STRING,
                temp STRING,
                weather STRING,
                wind STRING,
                forecast_date STRING,
                crawl_time STRING
            )
            ROW FORMAT DELIMITED
            FIELDS TERMINATED BY ','
            STORED AS TEXTFILE
            LOCATION '/bigdata/input/weather'
        """;
        
        String result1 = execute(createDb);
        System.out.println("创建数据库: " + (result1.contains("OK") || result1.isEmpty() ? "成功" : result1));
        
        String result2 = execute(createTable);
        System.out.println("创建表: " + (result2.contains("OK") || result2.isEmpty() ? "成功" : result2));
        
        return true;
    }
}