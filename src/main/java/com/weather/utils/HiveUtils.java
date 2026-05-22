package com.weather.utils;

import com.alibaba.fastjson.JSONArray;
import com.alibaba.fastjson.JSONObject;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.stereotype.Component;

import javax.sql.DataSource;
import java.sql.*;

@Component
public class HiveUtils {

    private static final Logger log = LoggerFactory.getLogger(HiveUtils.class);

    @Autowired
    @Qualifier("hiveDataSource")
    private DataSource dataSource;

    /** 测试Hive连接 */
    public boolean testConnection() {
        try (Connection conn = dataSource.getConnection()) {
            log.info("Hive connection test success");
            return true;
        } catch (SQLException e) {
            log.error("Hive connection test failed", e);
            return false;
        }
    }

    /** 执行任意 DDL/DML，返回是否成功 */
    public boolean exec(String sql) {
        try (Connection conn = dataSource.getConnection();
             Statement st = conn.createStatement()) {
            st.execute(sql);
            log.info("Hive exec: {}", sql);
            return true;
        } catch (SQLException e) {
            log.error("Hive exec error: {}", sql, e);
            return false;
        }
    }

    /** 查询返回 JSON（FastJSON） */
    public JSONArray query(String sql) {
        JSONArray arr = new JSONArray();
        try (Connection conn = dataSource.getConnection();
             Statement st = conn.createStatement()) {
            st.execute("set hive.execution.engine=tez");
            ResultSet rs = st.executeQuery(sql);
            ResultSetMetaData md = rs.getMetaData();
            int colCount = md.getColumnCount();
            while (rs.next()) {
                JSONObject obj = new JSONObject();
                for (int i = 1; i <= colCount; i++) {
                    obj.put(md.getColumnLabel(i), rs.getObject(i));
                }
                arr.add(obj);
            }
        } catch (SQLException e) {
            log.error("Hive query error: {}", sql, e);
        }
        return arr;
    }
}
