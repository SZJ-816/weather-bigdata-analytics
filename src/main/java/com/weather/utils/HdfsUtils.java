package com.weather.utils;

import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.fs.*;
import org.springframework.stereotype.Component;

import java.io.InputStream;
import java.io.OutputStream;
import java.nio.file.Files;
import java.nio.file.Paths;

@Component
public class HdfsUtils {
    
    private Configuration configuration;
    
    public HdfsUtils() {
        this.configuration = new Configuration();
        configuration.set("fs.defaultFS", "hdfs://192.168.146.128:9000");
        configuration.set("dfs.replication", "1");
    }
    
    public boolean uploadFile(String localPath, String hdfsPath) {
        try {
            FileSystem fs = FileSystem.get(configuration);
            Path src = new Path(localPath);
            Path dst = new Path(hdfsPath);
            fs.copyFromLocalFile(src, dst);
            fs.close();
            System.out.println("上传成功: " + localPath + " -> " + hdfsPath);
            return true;
        } catch (Exception e) {
            System.err.println("上传失败: " + e.getMessage());
            e.printStackTrace();
            return false;
        }
    }
    
    public boolean downloadFile(String hdfsPath, String localPath) {
        try {
            FileSystem fs = FileSystem.get(configuration);
            Path src = new Path(hdfsPath);
            Path dst = new Path(localPath);
            fs.copyToLocalFile(src, dst);
            fs.close();
            return true;
        } catch (Exception e) {
            System.err.println("下载失败: " + e.getMessage());
            return false;
        }
    }
    
    public boolean deleteFile(String hdfsPath) {
        try {
            FileSystem fs = FileSystem.get(configuration);
            Path path = new Path(hdfsPath);
            boolean result = fs.delete(path, true);
            fs.close();
            return result;
        } catch (Exception e) {
            System.err.println("删除失败: " + e.getMessage());
            return false;
        }
    }
    
    public boolean exists(String hdfsPath) {
        try {
            FileSystem fs = FileSystem.get(configuration);
            Path path = new Path(hdfsPath);
            boolean result = fs.exists(path);
            fs.close();
            return result;
        } catch (Exception e) {
            return false;
        }
    }
    
    public FileStatus[] listFiles(String hdfsPath) {
        try {
            FileSystem fs = FileSystem.get(configuration);
            Path path = new Path(hdfsPath);
            FileStatus[] files = fs.listStatus(path);
            fs.close();
            return files;
        } catch (Exception e) {
            System.err.println("列出文件失败: " + e.getMessage());
            return new FileStatus[0];
        }
    }
    
    public boolean mkdirs(String hdfsPath) {
        try {
            FileSystem fs = FileSystem.get(configuration);
            Path path = new Path(hdfsPath);
            boolean result = fs.mkdirs(path);
            fs.close();
            return result;
        } catch (Exception e) {
            System.err.println("创建目录失败: " + e.getMessage());
            return false;
        }
    }
}