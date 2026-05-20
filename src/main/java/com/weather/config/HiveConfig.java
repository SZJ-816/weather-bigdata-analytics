package com.weather.config;

import org.apache.commons.dbcp2.BasicDataSource;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import javax.sql.DataSource;

@Configuration
public class HiveConfig {

    @Value("${hive.jdbc.url}")
    private String url;

    @Value("${hive.jdbc.username}")
    private String username;

    @Value("${hive.jdbc.password}")
    private String password;

    @Value("${hive.jdbc.driver-class-name}")
    private String driver;

    @Value("${hive.jdbc.max-active}")
    private int maxActive;

    @Value("${hive.jdbc.max-idle}")
    private int maxIdle;

    @Value("${hive.jdbc.min-idle}")
    private int minIdle;

    @Value("${hive.jdbc.max-wait}")
    private long maxWait;

    @Bean(destroyMethod = "close")
    public DataSource hiveDataSource() {
        BasicDataSource ds = new BasicDataSource();
        ds.setDriverClassName(driver);
        ds.setUrl(url);
        ds.setUsername(username);
        ds.setPassword(password);
        ds.setMaxTotal(maxActive);
        ds.setMaxIdle(maxIdle);
        ds.setMinIdle(minIdle);
        ds.setMaxWaitMillis(maxWait);
        ds.setValidationQuery("SELECT 1");
        ds.setTestOnBorrow(true);
        return ds;
    }
}
