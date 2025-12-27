import requests
from bs4 import BeautifulSoup
import csv
import time
import re
import os

# 使用 Session 来保持会话和 Cookie
session = requests.Session()

# 桌面端请求头
headers = {
    "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
    "accept-encoding": "gzip, deflate, br, zstd",
    "accept-language": "zh-CN,zh;q=0.9",
    "cache-control": "no-cache",
    "cookie": 'bid=d1yf6P-KIWo; dbcl2="292415137:Qi10HjgdGHY"; ck=h0DR; push_noty_num=0; push_doumail_num=0; frodotk_db="539cf31b8b871cfbfad6d952a29556f1"; ap_v=0,6.0',
    "pragma": "no-cache",
    "priority": "u=0, i",
    "sec-ch-ua": '"Chromium";v="142", "Microsoft Edge";v="142", "Not_A Brand";v="99"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Windows"',
    "sec-fetch-dest": "document",
    "sec-fetch-mode": "navigate",
    "sec-fetch-site": "none",
    "sec-fetch-user": "?1",
    "upgrade-insecure-requests": "1",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36 Edg/142.0.0.0",
}


def clean_author_name(name):
    """去除作者名中的国家标识，如 [美] （丹麦），但保留英文名字格式如 (Sir E.H.Gombrich)"""
    if not name:
        return name

    name = name.strip()

    # 去除方括号【】和[]中的汉字
    def remove_square_brackets(match):
        content = match.group(1).strip()
        if re.match(r'^[\u4e00-\u9fa5]+$', content):
            return ''
        return match.group(0)

    name = re.sub(r'^【([^】]+)】\s*', remove_square_brackets, name)
    name = re.sub(r'^\[([^\]]+)\]\s*', remove_square_brackets, name)

    # 去除圆括号中的汉字
    def remove_round_brackets(match):
        content = match.group(1).strip()
        if re.match(r'^[\u4e00-\u9fa5]+$', content):
            return ''
        return match.group(0)

    name = re.sub(r'^（([^）]+)）\s*', remove_round_brackets, name)
    name = re.sub(r'^\(([^)]+)\)\s*', remove_round_brackets, name)

    # 去除作者名后的后缀词
    suffix_words = ['著', '主编', '讲述', '编', '译', '编著', '编译', '编写', '编撰', '编纂']
    for suffix in suffix_words:
        name = re.sub(r'\s+' + re.escape(suffix) + r'\s*$', '', name)
        name = re.sub(re.escape(suffix) + r'\s*$', '', name)

    return name.strip()


def parse_book_info(row):
    """解析单本图书信息"""
    book_info = {
        'rank': 0,
        'title': '',
        'author': '',
        'publisher': '',
        'publish_time': '',
        'price': '',
        'rating': '',
        'rating_count': '',
        'book_url': ''
    }

    try:
        # 书名和链接
        title_elem = row.find('div', class_='pl2')
        if title_elem:
            title_link = title_elem.find('a')
            if title_link:
                main_title = title_link.get('title', '').strip() or title_link.get_text(strip=True)
                subtitle_span = title_link.find('span', style=re.compile(r'font-size:12px'))
                if subtitle_span:
                    subtitle = subtitle_span.get_text(strip=True)
                    subtitle = re.sub(r'^\s*:\s*', '', subtitle)
                    book_info['title'] = f"{main_title} : {subtitle}" if subtitle else main_title
                else:
                    book_info['title'] = main_title
                book_info['book_url'] = title_link.get('href', '')

        # 评分
        rating_elem = row.find('span', class_='rating_nums')
        if rating_elem:
            book_info['rating'] = rating_elem.get_text(strip=True)

        # 评价人数
        star_div = row.find('div', class_='star')
        if star_div:
            people_elem = star_div.find('span', class_='pl')
            if people_elem:
                people_text = people_elem.get_text(strip=True)
                match = re.search(r'\(([^)]+)\)', people_text)
                if match:
                    book_info['rating_count'] = match.group(1).strip()

        # 作者、出版社、时间、价格信息
        info_elem = row.find('p', class_='pl')
        if info_elem:
            info_text = info_elem.get_text(strip=True)
            parts = [p.strip() for p in info_text.split('/')]

            if not parts:
                return book_info

            # 解析价格
            def is_price(text):
                text = text.strip()
                if '元' in text or 'CNY' in text.upper():
                    return True
                if re.search(r'(NT\$|USD\$|\$|€|£|¥)\s*\d+', text):
                    return True
                if re.match(r'^\d+\.?\d*$', text):
                    if re.match(r'^\d{4}$', text):
                        return False
                    return True
                return False

            def format_price(text):
                text = text.strip()
                if '元' in text or 'CNY' in text.upper() or re.search(r'(NT\$|USD\$|\$|€|£|¥)', text):
                    return text
                if re.match(r'^\d+\.?\d*$', text):
                    return text + '元'
                return text

            price_parts = []
            price_count = 0
            for i in range(len(parts) - 1, -1, -1):
                if is_price(parts[i]):
                    formatted_price = format_price(parts[i])
                    price_parts.insert(0, formatted_price)
                    price_count += 1
                else:
                    break

            if price_parts:
                book_info['price'] = '/'.join(price_parts)

            # 解析出版时间
            time_idx = len(parts) - 1 - price_count
            if time_idx >= 0:
                time_text = parts[time_idx]
                if (re.search(r'\d{4}[-/]\d', time_text) or
                        re.search(r'\d{4}[-/]\d{1,2}', time_text) or
                        re.match(r'^\d{4}$', time_text)):
                    book_info['publish_time'] = time_text
                    time_idx -= 1

            # 解析出版社
            publisher_idx = time_idx
            if publisher_idx >= 0:
                book_info['publisher'] = parts[publisher_idx]

            # 解析作者
            if len(parts) > 0:
                first_part = parts[0].strip()
                if '出版社' in first_part or '出版' in first_part:
                    book_info['author'] = ''
                else:
                    book_info['author'] = clean_author_name(first_part)

    except Exception as e:
        print(f"解析图书信息时出错: {e}")
        import traceback
        traceback.print_exc()

    return book_info


def crawl_douban_top250():
    """爬取豆瓣图书 Top250"""
    all_books = []
    base_url = "https://book.douban.com/top250"

    for page in range(10):
        start = page * 25
        url = f"{base_url}?start={start}"

        print(f"正在爬取第 {page + 1} 页 (start={start})...")

        try:
            response = session.get(url, headers=headers, timeout=10)

            if response.status_code != 200:
                print(f"⚠️ 第 {page + 1} 页请求失败，状态码: {response.status_code}")
                continue

            if "登录跳转" in response.text or ("登录" in response.text and "异常请求" in response.text):
                print(f"⚠️ 第 {page + 1} 页被重定向到登录页面，请更新 Cookie")
                break

            soup = BeautifulSoup(response.text, 'html.parser')
            indent_div = soup.find('div', class_='indent')

            if indent_div:
                tables = indent_div.find_all('table', width='100%')

                if tables:
                    for idx, table in enumerate(tables):
                        row = table.find('tr', class_='item')
                        if row:
                            book_info = parse_book_info(row)
                            book_info['rank'] = start + idx + 1
                            all_books.append(book_info)
                            print(f"  已解析: {book_info['rank']}. {book_info['title']}")
                    print(f"  本页共解析 {len(tables)} 本图书")
                else:
                    print(f"⚠️ 第 {page + 1} 页未找到table")
            else:
                print(f"⚠️ 第 {page + 1} 页未找到div.indent")

            time.sleep(1)

        except Exception as e:
            print(f"⚠️ 第 {page + 1} 页爬取出错: {e}")
            import traceback
            traceback.print_exc()
            continue

    return all_books


def parse_book_detail(url):
    """解析图书详情页，提取内容简介和评论"""
    detail_info = {
        'book_url': url,
        'intro': '',
        'comments': []
    }

    try:
        print(f"正在访问: {url}")
        response = session.get(url, headers=headers, timeout=10)

        if response.status_code != 200:
            print(f"⚠️ 请求失败，状态码: {response.status_code}")
            return detail_info

        if "登录跳转" in response.text or ("登录" in response.text and "异常请求" in response.text):
            print("⚠️ 被重定向到登录页面，请更新 Cookie")
            return detail_info

        soup = BeautifulSoup(response.text, 'html.parser')

        # 提取内容简介
        intro_content = soup.find('div', class_='intro')
        if intro_content:
            paragraphs = intro_content.find_all('p')
            intro_texts = []
            for p in paragraphs:
                text = p.get_text(strip=True)
                if text and '展开全部' not in text and '(展开全部)' not in text:
                    intro_texts.append(text)
            if intro_texts:
                detail_info['intro'] = '\n'.join(intro_texts)

        # 提取评论（3条）
        comments_section = soup.find('div', id='comments-section')
        if comments_section:
            comment_list = comments_section.find('div', class_='comment-list', id='score')
            if comment_list:
                comment_items = comment_list.find_all('li', class_='comment-item')[:3]

                for item in comment_items:
                    comment_info = {}

                    content_elem = item.find('span', class_='short')
                    if content_elem:
                        comment_info['content'] = content_elem.get_text(strip=True)

                    user_elem = item.find('a', class_='comment-info')
                    if user_elem:
                        comment_info['user'] = user_elem.get_text(strip=True)

                    rating_elem = item.find('span', class_=re.compile(r'allstar\d+'))
                    if rating_elem:
                        rating_title = rating_elem.get('title', '')
                        comment_info['rating'] = rating_title

                    time_elem = item.find('a', class_='comment-time')
                    if time_elem:
                        comment_info['time'] = time_elem.get_text(strip=True)

                    vote_elem = item.find('span', class_='vote-count')
                    if vote_elem:
                        comment_info['votes'] = vote_elem.get_text(strip=True)

                    if comment_info.get('content'):
                        detail_info['comments'].append(comment_info)

        print(f"✅ 成功提取内容简介和 {len(detail_info['comments'])} 条评论")

    except Exception as e:
        print(f"⚠️ 解析出错: {e}")
        import traceback
        traceback.print_exc()

    return detail_info


def update_csv_with_details(csv_filename='douban_top250.csv'):
    """从CSV读取图书链接，爬取详情并更新CSV"""

    if not os.path.exists(csv_filename):
        print(f"⚠️ CSV文件不存在: {csv_filename}")
        return

    # 读取CSV文件
    books = []
    with open(csv_filename, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        books = list(reader)

    # 检查是否需要添加新列
    new_fields = ['intro', 'comment1', 'comment2', 'comment3']
    if fieldnames:
        for field in new_fields:
            if field not in fieldnames:
                fieldnames.append(field)

    # 为每本书添加新字段
    for book in books:
        for field in new_fields:
            if field not in book:
                book[field] = ''

    print(f"开始处理 {len(books)} 本图书...")
    print("=" * 80)

    # 遍历每本书，爬取详情
    for idx, book in enumerate(books, 1):
        book_url = book.get('book_url', '').strip()

        # 如果已经有简介，跳过
        if book.get('intro', '').strip():
            print(f"[{idx}/{len(books)}] 跳过（已有简介）: {book.get('title', '')[:30]}...")
            continue

        if not book_url:
            print(f"[{idx}/{len(books)}] ⚠️ 跳过（无链接）: {book.get('title', '')[:30]}...")
            continue

        # 处理相对URL
        if not book_url.startswith('http'):
            book_url = 'https://book.douban.com' + book_url

        print(f"\n[{idx}/{len(books)}] 正在处理: {book.get('title', '')[:30]}...")

        # 爬取详情
        detail = parse_book_detail(book_url)

        # 更新简介
        book['intro'] = detail.get('intro', '')

        # 更新评论（3条）
        comments = detail.get('comments', [])
        for i in range(3):
            comment_field = f'comment{i + 1}'
            if i < len(comments):
                comment = comments[i]
                comment_text = f"{comment.get('user', '')} | {comment.get('rating', '')} | {comment.get('time', '')} | {comment.get('votes', '')} | {comment.get('content', '')}"
                book[comment_field] = comment_text
            else:
                book[comment_field] = ''

        # 每处理10本保存一次
        if idx % 10 == 0:
            save_csv(books, csv_filename, fieldnames)
            print(f"已保存进度（处理了 {idx} 本）...")

        time.sleep(1)

    # 最终保存
    save_csv(books, csv_filename, fieldnames)
    print(f"\n✅ 完成！共处理 {len(books)} 本图书")
    print(f"数据已保存到 {csv_filename}")


def save_csv(books, filename, fieldnames=None):
    """保存CSV文件"""
    if not fieldnames:
        fieldnames = ['rank', 'title', 'author', 'publisher', 'publish_time', 'price',
                      'rating', 'rating_count', 'book_url', 'intro', 'comment1', 'comment2', 'comment3']

    with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(books)


if __name__ == "__main__":
    print("开始爬取豆瓣图书 Top250...")
    print("=" * 80)

    # 第一步：爬取Top250列表
    books = crawl_douban_top250()

    if books:
        print(f"\n✅ 爬取完成！共获取 {len(books)} 本图书")
        save_csv(books, 'douban_top250.csv')

        # 显示前5本作为预览
        print("\n前5本图书预览：")
        print("-" * 80)
        for book in books[:5]:
            print(f"排名: {book['rank']}")
            print(f"书名: {book['title']}")
            print(f"作者: {book['author']}")
            print(f"出版社: {book['publisher']}")
            print(f"出版时间: {book['publish_time']}")
            print(f"价格: {book['price']}")
            print(f"评分: {book['rating']} ({book['rating_count']})")
            print(f"链接: {book['book_url']}")
            print("-" * 80)

        # 第二步：爬取详细信息（简介和评论）
        print("\n开始获取图书详细信息...")
        update_csv_with_details('douban_top250.csv')
    else:
        print("\n⚠️ 未能获取到图书数据")