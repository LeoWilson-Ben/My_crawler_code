import urllib3
from bs4 import BeautifulSoup
import json
import time

# 禁用不安全请求警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 目标URL：豆瓣首页
url = "https://www.douban.com/"
# 模拟浏览器请求头（关键：避免被识别为爬虫）
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8"
}

try:
    # 创建PoolManager实例，禁用SSL验证
    http = urllib3.PoolManager(cert_reqs='CERT_NONE')

    # 发送GET请求，设置超时和重试
    response = http.request(
        'GET',
        url,
        headers=headers,
        timeout=urllib3.Timeout(connect=10, read=10),
        retries=urllib3.Retry(total=3, backoff_factor=0.3)
    )

    # 检查HTTP状态码
    if response.status != 200:
        raise Exception(f"HTTP请求失败，状态码: {response.status}")

    # 解析HTML内容
    html_content = response.data.decode('utf-8')
    soup = BeautifulSoup(html_content, 'html.parser')

    # 提取网页标题
    title = soup.title.string

    # 提取指定div内容
    note_fl_div = soup.select_one('div.note-fl')

    # 提取用户信息
    user_name = note_fl_div.select_one('div.meta a:not(.rec_nums)').text
    user_url = note_fl_div.select_one('div.meta a:not(.rec_nums)')['href']
    user_avatar = note_fl_div.select_one('div.meta img')['src']

    # 提取帖子信息
    post_title = note_fl_div.select_one('div.title a').text.strip()
    post_url = note_fl_div.select_one('div.title a')['href']
    post_abstract = note_fl_div.select_one('div.abstract').text.strip()

    # 提取互动数据
    interactions = note_fl_div.select_one('div.meta a.rec_nums').text
    responses = interactions.split('回应')[0].strip()
    likes = interactions.split('赞')[0].split('回应')[-1].strip()
    shares = interactions.split('赞')[-1].split('转发')[0].strip()

    # 构建数据字典
    data = {
        "page_title": title,
        "user_info": {
            "name": user_name,
            "url": user_url,
            "avatar": user_avatar
        },
        "post_info": {
            "title": post_title,
            "url": post_url,
            "abstract": post_abstract
        },
        "interactions": {
            "responses": responses,
            "likes": likes,
            "shares": shares
        }
    }

    # 保存为JSON文件
    with open('douban_data_urllib3.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

    print("数据已成功保存到 douban_data_urllib3.json")

except Exception as e:
    print("解析出错:", e)