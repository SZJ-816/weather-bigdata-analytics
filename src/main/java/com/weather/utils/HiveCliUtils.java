package com.weather.utils;

import com.alibaba.fastjson.JSONArray;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Component;

/**
 * 简化版 Hive CLI 工具，使用 JDBC 直接执行查询并返回 JSON。
 * 这里实现最基本的 execQuery 方法，满足 WeatherService 的需求。
 */
@Component
public class HiveCliUtils {
    private static final Logger log = LoggerFactory.getLogger(HiveCliUtils.class);

    private final HiveUtils hiveUtils;

    @Autowired
    public HiveCliUtils(HiveUtils hiveUtils) {
        this.hiveUtils = hiveUtils;
    }

    /** 执行 SQL 并返回结果 JSONArray */
    public JSONArray executeQuery(String sql) {
        log.info("Hive CLI exec query: {}", sql);
        return hiveUtils.query(sql);
    }
}
