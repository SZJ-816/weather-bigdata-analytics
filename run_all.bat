@echo off
chcp 65001 >nul
echo ========================================
echo   天气大数据分析平台 - 一键刷新
echo ========================================
echo.

REM ========== 配置 ==========
set PROJECT_DIR=D:\workspace\short-video-analyzer
set JAVA_HOME=D:\install\java\jdk1.8.0_151
set VM_HOST=192.168.146.128
set VM_USER=root
set VM_PASS=123456

echo [1/5] 启动VM服务...
echo.

echo [2/5] 爬取天气数据...
python "%PROJECT_DIR%\src\python\weather_crawler.py"
if errorlevel 1 (
    echo Python爬取失败！
    pause
    exit /b 1
)
echo.

echo [3/5] 上传数据到HDFS...
echo 请确保VM的Hadoop服务已启动
echo.

echo [4/5] 加载数据到Hive...
echo 请确保VM的HiveServer2已启动
echo.

echo [5/5] 启动Spring Boot...
echo 停止旧进程...
netstat -ano | findstr :8080 | findstr LISTENING > tmp_port.txt
for /f "tokens=5" %%a in (tmp_port.txt) do taskkill /F /PID %%a 2>nul
del tmp_port.txt 2>nul

echo 启动Spring Boot...
start "Spring Boot" "%JAVA_HOME%\bin\java" -jar "%PROJECT_DIR%\target\weather-analytics-1.0.0.jar"

echo.
echo ========================================
echo   启动完成！
echo   Spring Boot: http://localhost:8080
echo   HDFS Web: http://192.168.146.128:9870
echo   YARN: http://192.168.146.128:8088
echo ========================================
pause