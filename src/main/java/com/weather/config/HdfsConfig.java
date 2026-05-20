package com.weather.config;


import org.apache.hadoop.fs.FileSystem;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import java.net.URI;

@Configuration
public class HdfsConfig {

    @Value("${hdfs.uri}")
    private String uri;

    @Value("${hdfs.user}")
    private String user;

    @Bean(destroyMethod = "close")
    public FileSystem fileSystem() throws Exception {
        org.apache.hadoop.conf.Configuration conf = new org.apache.hadoop.conf.Configuration();
        conf.set("fs.defaultFS", uri);
        return FileSystem.get(new URI(uri), conf, user);
    }
}
