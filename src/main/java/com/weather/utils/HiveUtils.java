package com.weather.utils;

import java.sql.*;

public class HiveUtils {
    
    private static final String DRIVER_NAME = "org.apache.hive.jdbc.Hive2Driver";
    private static final String URL = "jdbc:hive2://192.168.146.128:10000/weather_db";
    
    static {
        try {
            Class.forName(DRIVER_NAME);
        } catch (ClassNotFoundException e) {
            System.err.println("Hive驱动加载失败: " + e.getMessage());
        }
    }
    
    public Connection getConnection() {
        try {
            return DriverManager.getConnection(URL, "root", "");
        } catch (SQLException e) {
            System.err.println("Hive连接失败: " + e.getMessage());
            return null;
        }
    }
    
    public boolean execute(String sql) {
        try (Connection conn = getConnection();
             Statement stmt = conn.createStatement()) {
            return stmt.execute(sql);
        } catch (SQLException e) {
            System.err.println("SQL执行失败: " + sql + " - " + e.getMessage());
            return false;
        }
    }
    
    public ResultSet query(String sql) {
        try {
            Connection conn = getConnection();
            Statement stmt = conn.createStatement();
            return stmt.executeQuery(sql);
        } catch (SQLException e) {
            System.err.println("查询失败: " + e.getMessage());
            return null;
        }
    }
    
    public boolean createDatabase(String dbName) {
        return execute("CREATE DATABASE IF NOT EXISTS " + dbName);
    }
    
    public boolean createTable(String createSQL) {
        return execute(createSQL);
    }
    
    public void close() {
        // Connection会被自动关闭
    }
}