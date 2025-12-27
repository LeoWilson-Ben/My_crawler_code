import gzip
import time
from io import BytesIO
import os
import logging
import requests
import subprocess

# ================= 参数配置 =================
userIndex = "36646232323737623736336561653532643163376534376563633239326466395f31302e3231392e35382e3134335f32303233313430303139333734"    #标志号
userId = "2023140019374"       #学号
password = "4ebe537275821bfa4ceaced51c740343cc868b9c9aef48d34c4f89149c903ffff9a902e08eeaacd009254978f4604b1ca98f7694ce5e8563e8266739ddad097f8bd1c7de1c4f7d3a1ccadad98d86ae22eb24b4b8399706030ab7489650f13cbf123340fc9576aa6837716037e912439a3e95a1e173401364c3c94d28891a9201"
#密文
# 目标WiFi名称
SSID = "SIAS-STU"
# ================= 日志配置 =================
DESKTOP = os.path.join(os.path.expanduser("~"), "Desktop")
LOG_FILE = os.path.join(DESKTOP, "auto_login.log")  # 日志放在桌面
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    encoding="utf-8"
)
# 通用配置
BASE_URL = "http://172.16.200.101"

# 检查登录状态
def check_login_status():
    COOKIES = {
        'EPORTAL_COOKIE_OPERATORPWD': '',
        'EPORTAL_COOKIE_SERVER': '',
        'EPORTAL_AUTO_LAND': '',
        'EPORTAL_COOKIE_DOMAIN': '',
        'EPORTAL_COOKIE_SERVER_NAME': '',
        'EPORTAL_COOKIE_USERNAME': '',
        'EPORTAL_COOKIE_PASSWORD': '',
        'EPORTAL_COOKIE_SAVEPASSWORD': 'false',
        'EPORTAL_COOKIE_NEWV': '',
        'EPORTAL_USER_GROUP': '2023%E6%9C%AC%E7%A7%91',
        'JSESSIONID': 'A05B5DB8DFC9D19934CE07669231B161',
    }

    headers = {
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Connection': 'keep-alive',
        'Referer': 'http://172.16.200.101/eportal/index.jsp?wlanuserip=f94d1255be059576127cc46aa52416fc&wlanacname=00867fbd3fe79d7676e9bd420bb59ec2&ssid=&nasip=6db2277b763eae52d1c7e47ecc292df9&snmpagentip=&mac=8bd6acc81be8a1eed8fe576f904300d1&t=wireless-v2&url=e01bc023058b4504c70a9d335c8b7c1bf9d911ce957ba6ab&apmac=&nasid=00867fbd3fe79d7676e9bd420bb59ec2&vid=ebb6a80136b1c6f6&port=6776ec925e015d87&nasportid=feceb12efdeb97ae3bf96b30831349e67f3a46cc74cba804529e6348b1d5e61a9252210d67298d13',
        'Upgrade-Insecure-Requests': '1',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36 Edg/139.0.0.0',
    }

    params = {
        'userIndex': userIndex,
        'keepaliveInterval': '0',
    }

    try:
        response = requests.get(
            f"{BASE_URL}/eportal/success.jsp",
            params=params,
            headers=headers,
            cookies=COOKIES,
            verify=False,
            timeout=10
        )

        # 处理gzip压缩内容

        decompressed_data = gzip.GzipFile(fileobj=BytesIO(response.content)).read()
        content = decompressed_data.decode("gbk", errors="replace")


        return "登录成功" in content
    except Exception as e:
        logging.error(f"[状态检查] 异常: {e}")
        return False



# 执行登录操作
def login():
    headers = {
        'Accept': '*/*',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
        'Connection': 'keep-alive',
        'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
        'Origin': BASE_URL,
        'Referer': 'http://172.16.200.101/eportal/index.jsp?wlanuserip=f94d1255be059576127cc46aa52416fc&wlanacname=00867fbd3fe79d7676e9bd420bb59ec2&ssid=&nasip=6db2277b763eae52d1c7e47ecc292df9&snmpagentip=&mac=8bd6acc81be8a1eed8fe576f904300d1&t=wireless-v2&url=e01bc023058b4504c70a9d335c8b7c1bf9d911ce957ba6ab&apmac=&nasid=00867fbd3fe79d7676e9bd420bb59ec2&vid=ebb6a80136b1c6f6&port=6776ec925e015d87&nasportid=feceb12efdeb97ae3bf96b30831349e67f3a46cc74cba804529e6348b1d5e61a9252210d67298d13',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36 Edg/139.0.0.0',
    }

    params = {'method': 'login'}

    data = {
        'userId': userId,
        'password': password,
        'service': '',
        'queryString': 'wlanuserip%3Df94d1255be059576127cc46aa52416fc%26wlanacname%3D00867fbd3fe79d7676e9bd420bb59ec2%26ssid%3D%26nasip%3D6db2277b763eae52d1c7e47ecc292df9%26snmpagentip%3D%26mac%3D8bd6acc81be8a1eed8fe576f904300d1%26t%3Dwireless-v2%26url%3De01bc023058b4504c70a9d335c8b7c1bf9d911ce957ba6ab%26apmac%3D%26nasid%3D00867fbd3fe79d7676e9bd420bb59ec2%26vid%3Debb6a80136b1c6f6%26port%3D6776ec925e015d87%26nasportid%3Dfeceb12efdeb97ae3bf96b30831349e67f3a46cc74cba804529e6348b1d5e61a9252210d67298d13',
        'operatorPwd': '',
        'operatorUserId': '',
        'validcode': '',
        'passwordEncrypt': 'true',
    }

    try:
        response = requests.post(
            f"{BASE_URL}/eportal/InterFace.do",
            params=params,
            headers=headers,
            data=data,
            verify=False,
            timeout=10
        )

        return response.json()
    except Exception as e:
        logging.error(f"[登录请求] 发送失败: {e}")
        return None
def try_login_with_retry(max_retries=30000, retry_interval=3):
    """带重试机制的登录"""
    for attempt in range(1, max_retries + 1):
        login_result = login()
        if login_result:
            result = login_result.get("result", "")
            msg = login_result.get("message", "")
            if result == "success":
                logging.info(f"[登录结果] ✅ 登录成功 (message: {msg}) [第{attempt}次尝试]")
                return True
            else:
                logging.warning(f"[登录结果] ❌ 登录失败 (result={result}, message={msg}) [第{attempt}次尝试]")
        else:
            logging.error(f"[登录结果] ❌ 登录请求未返回数据 [第{attempt}次尝试]")

        if attempt < max_retries:
            logging.info(f"[登录重试] {retry_interval} 秒后进行第 {attempt+1} 次尝试...")
            time.sleep(retry_interval)

    logging.error("[登录结果] ❌ 连续尝试均失败，放弃本轮登录")
    return False

def connect_wifi(ssid: str, max_retries: int = 3, retry_interval: int = 3) -> bool:
    """
    连接指定 WiFi，带重试机制
    :param ssid: WiFi 名称
    :param max_retries: 最大重试次数
    :param retry_interval: 每次失败后的等待时间（秒）
    :return: 是否连接成功
    """
    for attempt in range(1, max_retries + 1):
        result = subprocess.run(
            f'netsh wlan connect name="{ssid}"',
            shell=True,
            capture_output=True,
            text=True
        )

        if "已成功完成连接" in result.stdout:
            logging.info(f"[WiFi连接] ✅ 已连接到 {ssid} (第{attempt}次尝试)")
            print(f"已连接到 {ssid}")
            return True
        else:
            logging.warning(f"[WiFi连接] ❌ 第{attempt}次连接失败，{retry_interval} 秒后重试...")
            print(f"第{attempt}次连接失败，重试中...")
            time.sleep(retry_interval)

    logging.error(f"[WiFi连接] ❌ 多次尝试后仍未能连接到 {ssid}")
    return False


if __name__ == "__main__":

    # 等待网络服务就绪
    time.sleep(30)

    # 尝试连接 WiFi
    if not connect_wifi(SSID, max_retries=3000, retry_interval=3):
        logging.error("无法连接到 WiFi，程序退出")


    logging.info("========== 自动登录脚本启动 ==========")
    while True:
        logging.info("[主循环] 开始检查登录状态...")
        if check_login_status():
            logging.info("[状态检查] ✅ 已经处于登录状态")
        else:
            logging.warning("[状态检查] ❌ 未登录，尝试重新登录...")
            try_login_with_retry()

        # 每 30 分钟检查一次
        logging.info("[主循环] 等待 30 分钟后再次检查...\n")
        time.sleep(10)