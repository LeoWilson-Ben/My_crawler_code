import requests
from lxml import etree
import json
import time
from bs4 import BeautifulSoup
# 目标URL：豆瓣首页
url = "https://www.douban.com/"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8"
}

try:
    #设置超时和重试
    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()  # 检查请求状态

    # 创建XPath解析器
    parser = etree.HTMLParser()
    tree = etree.fromstring(response.text, parser)

    # 使用XPath提取数据
    user_name = tree.xpath('//div[@class="note-fl"]/div[@class="meta"][1]/a[2]/text()')[0]
    user_url = tree.xpath('//div[@class="note-fl"]/div[@class="meta"][1]/a[2]/@href')[0]
    user_avatar = tree.xpath('//div[@class="note-fl"]/div[@class="meta"][1]//img/@src')[0]

    post_title = tree.xpath('//div[@class="title"]/a/text()')[0].strip()
    post_url = tree.xpath('//div[@class="title"]/a/@href')[0]

    # 提取摘要文本并清理
    abstract_nodes = tree.xpath('//div[@class="abstract"]/text()')
    post_abstract = ''.join([node.strip() for node in abstract_nodes if node.strip()])

    # 提取互动数据
    responses = tree.xpath('//a[@class="rec_nums"]/span[1]/text()')[0].replace('回应', '')
    likes = tree.xpath('//a[@class="rec_nums"]/span[2]/text()')[0].replace('赞', '')
    shares = tree.xpath('//a[@class="rec_nums"]/span[3]/text()')[0].replace('转发', '')

    # 打印结果
    print(f"用户名: {user_name}")
    print(f"用户主页: {user_url}")
    print(f"用户头像: {user_avatar}")
    print(f"帖子标题: {post_title}")
    print(f"帖子链接: {post_url}")
    print(f"帖子摘要: {post_abstract[:50]}...")
    print(f"回应数: {responses}")
    print(f"点赞数: {likes}")
    print(f"转发数: {shares}")

    # 使用BeautifulSoup解析HTML
    soup = BeautifulSoup(response.text, 'html.parser')

    # 提取网页标题
    title = soup.title.string

    # 提取指定div内容
    note_fl_div = soup.select_one('div.note-fl')

    # 提取用户信息
    user_name = user_name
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
    with open('douban_data.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

    print("数据已成功保存到 douban_data.json")

except Exception as e:
    print("解析出错:", e)