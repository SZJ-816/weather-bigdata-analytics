# -*- coding: utf-8 -*-
"""
天气大数据分析平台 - 一键刷新脚本
功能：Python爬取 → HDFS上传 → Hive加载 → Spring Boot自动重启
"""
import os
import sys
import time
import subprocess
import paramiko

# ========== 配置 ==========
PROJECT_DIR = r"D:\workspace\short-video-analyzer"
JAVA_HOME = r"D:\install\java\jdk1.8.0_151"
JAR_FILE = os.path.join(PROJECT_DIR, "target", "weather-analytics-1.0.0.jar")

VM_HOST = "192.168.146.128"
VM_USER = "root"
VM_PASS = "123456"
SSH_KEY_PASSWORD = "123456"

def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}")

def run_command(cmd, shell=True):
    """运行Windows命令"""
    result = subprocess.run(cmd, shell=shell, capture_output=True, text=True)
    return result.returncode, result.stdout, result.stderr

def start_ssh():
    """连接VM"""
    log("连接虚拟机...")
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    # 使用密钥
    key_path = os.path.join(os.environ['USERPROFILE'], '.ssh', 'id_ed25519')
    key = paramiko.Ed25519Key.from_private_key_file(key_path, password=SSH_KEY_PASSWORD)
    client.connect(VM_HOST, 22, VM_USER, pkey=key, timeout=10)
    log("VM连接成功")
    return client

def check_vm_services(client):
    """检查VM服务状态"""
    log("检查VM服务...")
    
    # 检查HDFS和HiveServer2
    stdin, stdout, stderr = client.exec_command(
        'netstat -tlnp 2>/dev/null | grep -E "9000|10000" | wc -l'
    )
    services = int(stdout.read().decode().strip())
    
    # 检查Hive数据
    stdin, stdout, stderr = client.exec_command(
        '/opt/hive/bin/hive -e "SELECT COUNT(*) FROM weather_db.weather_raw;" 2>/dev/null | tail -1'
    )
    count = stdout.read().decode().strip()
    
    log(f"  HDFS/HiveServer2: {'运行中' if services >= 2 else '未启动'}")
    log(f"  Hive数据量: {count}")
    return services >= 2

def crawl_weather_data():
    """Python爬取数据"""
    log("开始爬取天气数据...")
    
    crawler_script = os.path.join(PROJECT_DIR, "src", "python", "weather_crawler.py")
    code, stdout, stderr = run_command(f'python "{crawler_script}"')
    
    if code == 0:
        log(f"  爬取成功: {stdout.strip()}")
    else:
        log(f"  爬取失败: {stderr}")
        return False
    return True

def upload_to_hdfs(client):
    """上传到HDFS"""
    log("上传数据到HDFS...")
    
    local_file = os.path.join(PROJECT_DIR, "data", "weather_data.csv")
    
    # 读取本地文件并上传到VM
    sftp = client.open_sftp()
    with open(local_file, 'rb') as f:
        data = f.read()
    with sftp.file('/root/weather_data.csv', 'wb') as f:
        f.write(data)
    sftp.close()
    log("  上传到VM完成")
    
    # 上传到HDFS
    commands = [
        '/opt/hadoop/bin/hdfs dfs -mkdir -p /bigdata/input/weather',
        '/opt/hadoop/bin/hdfs dfs -put /root/weather_data.csv /bigdata/input/weather/'
    ]
    
    for cmd in commands:
        stdin, stdout, stderr = client.exec_command(cmd)
        if stderr.read():
            log(f"  警告: {stderr.read().decode()}")
    
    log("  HDFS上传完成")

def load_to_hive(client):
    """加载到Hive"""
    log("加载数据到Hive...")
    
    # 先清空旧数据，再加载新数据
    cmd = '/opt/hive/bin/hive -e "TRUNCATE TABLE weather_db.weather_raw; LOAD DATA LOCAL INPATH \'/root/weather_data.csv\' INTO TABLE weather_db.weather_raw; SELECT COUNT(*) FROM weather_db.weather_raw;"'
    
    stdin, stdout, stderr = client.exec_command(cmd)
    output = stdout.read().decode()
    log(f"  {output.strip()}")
    log("  Hive加载完成")

def restart_spring_boot():
    """重启Spring Boot"""
    log("重启Spring Boot...")
    
    # 查找并停止旧进程
    code, stdout, stderr = run_command('netstat -ano | findstr :8080 | findstr LISTENING')
    if stdout:
        for line in stdout.strip().split('\n'):
            parts = line.split()
            if len(parts) >= 5:
                pid = parts[-1]
                run_command(f'taskkill /F /PID {pid}')
    
    # 启动新的Spring Boot
    cmd = f'"{JAVA_HOME}\\bin\\java" -jar "{JAR_FILE}"'
    subprocess.Popen(cmd, shell=True, cwd=PROJECT_DIR)
    log("  Spring Boot启动中 (http://localhost:8080)")

def main():
    print("=" * 50)
    print("  天气大数据分析平台 - 一键刷新")
    print("=" * 50)
    
    try:
        # 1. 连接VM并检查服务
        client = start_ssh()
        if not check_vm_services(client):
            log("错误: VM服务未启动，请先启动Hadoop和Hive")
            return
        
        # 2. 爬取数据
        if not crawl_weather_data():
            return
        
        # 3. 上传到HDFS
        upload_to_hdfs(client)
        
        # 4. 加载到Hive
        load_to_hive(client)
        
        client.close()
        
        # 5. 重启Spring Boot
        restart_spring_boot()
        
        print("=" * 50)
        print("  完成！")
        print("  API: http://localhost:8080")
        print("  HDFS: http://192.168.146.128:9870")
        print("  YARN: http://192.168.146.128:8088")
        print("=" * 50)
        
    except Exception as e:
        log(f"错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()