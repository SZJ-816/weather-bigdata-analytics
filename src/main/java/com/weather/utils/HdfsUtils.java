package com.weather.utils;

import org.apache.hadoop.fs.*;
import org.apache.hadoop.io.IOUtils;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.stereotype.Component;

import java.io.FileInputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.util.ArrayList;
import java.util.List;

@Component
public class HdfsUtils {

    private static final Logger log = LoggerFactory.getLogger(HdfsUtils.class);

    @Autowired
    @Qualifier("fileSystem")
    private FileSystem fs;

    /** 创建目录（递归） */
    public boolean mkdirs(String dir) {
        try {
            Path p = new Path(dir);
            if (fs.exists(p)) {
                log.info("HDFS 目录已存在: {}", dir);
                return true;
            }
            boolean ok = fs.mkdirs(p);
            log.info("创建 HDFS 目录 {} : {}", dir, ok);
            return ok;
        } catch (Exception e) {
            log.error("创建目录失败 {}", dir, e);
            return false;
        }
    }

    /** 上传本地文件到 HDFS（覆盖） */
    public boolean upload(String localPath, String hdfsPath) {
        try (InputStream in = new FileInputStream(localPath);
             OutputStream out = fs.create(new Path(hdfsPath), true)) {
            IOUtils.copyBytes(in, out, 4096, true);
            log.info("上传成功 {} -> {}", localPath, hdfsPath);
            return true;
        } catch (Exception e) {
            log.error("上传失败 {} -> {}", localPath, hdfsPath, e);
            return false;
        }
    }

    /** 列出目录下所有文件（返回完整 HDFS URI） */
    public List<String> listFiles(String dir) {
        List<String> list = new ArrayList<>();
        try {
            RemoteIterator<LocatedFileStatus> it = fs.listFiles(new Path(dir), false);
            while (it.hasNext()) {
                LocatedFileStatus file = it.next();
                list.add(file.getPath().toString());
            }
        } catch (Exception e) {
            log.error("列文件失败 {}", dir, e);
        }
        return list;
    }
}
