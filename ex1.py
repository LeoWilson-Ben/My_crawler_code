import time
import json
import random
import pandas as pd
import pyautogui
from selenium import webdriver
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import os

# 🌐 浏览器初始化模块
def init_driver():
    """初始化Edge浏览器驱动"""
    driver = webdriver.Chrome()
    return driver


def open_homepage(driver, url):
    """打开指定网址的小红书首页"""
    driver.get(url)


# 🔑 登录认证模块
def click_login_button(driver):
    """定位并点击登录按钮（使用JavaScript点击更可靠）"""
    try:
        # 使用显式等待确保元素加载完成
        login_button = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, 'button#login-btn.reds-button-new.login-btn.large.primary'))
        )
        driver.execute_script("arguments[0].click();", login_button)
        print("✅ 登录按钮点击成功！")
    except Exception as e:
        print(f"❌ 登录按钮未找到: {e}")


def wait_for_manual_login():
    """等待用户手动完成登录（包含随机等待时间模拟真人操作）"""
    print("⏳ 请手动完成登录...")
    input("请手动完成登录后，按 Enter 继续...")



# 🍪 Cookies管理模块
def save_cookies(driver, cookies_path):
    """保存当前会话的Cookies到JSON文件"""
    cookies = driver.get_cookies()
    try:
        with open(cookies_path, "w", encoding="utf-8") as f:
            json.dump(cookies, f, ensure_ascii=False, indent=4)
        print(f"✅ Cookies 已保存到 {cookies_path}！")
    except Exception as e:
        print(f"❌ Cookies 保存失败: {e}")


def load_cookies(driver, cookies_path):
    """从文件加载Cookies实现免登录"""
    try:
        with open(cookies_path, "r", encoding="utf-8") as f:
            cookies = json.load(f)

        # 逐个添加Cookie并刷新页面
        for cookie in cookies:
            driver.add_cookie(cookie)
        driver.refresh()
        print("🔄 已加载 Cookies 并刷新页面")
    except Exception as e:
        print(f"❌ 加载 Cookies 失败: {e}")
# ⚙️ 配置模块
def config():
    """初始化配置并完成首次登录"""
    driver = init_driver()
    open_homepage(driver, "https://www.xiaohongshu.com")
    click_login_button(driver)
    wait_for_manual_login()
    return driver, "xiaohongshu_cookies.json"

# 🔍 搜索关键词
def search_keyword(driver, keyword):
    """输入关键词并搜索"""
    search_input = driver.find_element(By.CSS_SELECTOR, "input#search-input")
    search_input.send_keys(keyword)
    time.sleep(random.uniform(1, 2))  # 等待输入完成

    search_button = driver.find_element(By.CSS_SELECTOR, "div.search-icon")
    ActionChains(driver).move_to_element(search_button).click().perform()
    print(f"🔍 已搜索: {keyword}")
    time.sleep(random.uniform(3, 4))  # 等待搜索结果加载
    return driver


# 📜 获取所有帖子 data-index
def get_visible_posts(driver):
    """获取当前可见的所有帖子 data-index 和对应的链接"""
    feeds_container = driver.find_element(By.CLASS_NAME, "feeds-container")
    note_items = feeds_container.find_elements(By.CLASS_NAME, "note-item")

    posts = {}
    for note in note_items:
        try:
            data_index = int(note.get_attribute("data-index"))  # 获取 data-index
            link_element = note.find_element(By.CSS_SELECTOR, "a.cover.mask.ld")
            post_url = link_element.get_attribute("href")  # 获取帖子链接
            posts[data_index] = post_url
        except Exception:
            continue

    return posts


# 📌 提取帖子详情
def extract_post_info(driver):
    title, desc, likes, collections, comments ,date_text= "", "", "0", "0", "0",""

    try:
        title = driver.find_element(By.CSS_SELECTOR, "div#detail-title").text
    except Exception:
        pass

    try:
        desc_element = driver.find_element(By.CSS_SELECTOR, "div#detail-desc span.note-text")
        desc = desc_element.text.strip()
    except Exception:
        pass

    try:
        data_element = driver.find_element(By.XPATH, '//*[@id="noteContainer"]/div[4]/div[2]/div[1]/div[3]')
        date_text = data_element.find_element(By.CLASS_NAME, "date")
        date_text = date_text.text
    except Exception:
        pass
    try:
        count_container = driver.find_element(By.XPATH, '//*[@id="noteContainer"]/div[4]/div[3]/div/div/div[1]/div[2]/div/div[1]')
        counts = count_container.find_elements(By.CLASS_NAME, "count")

        if len(counts) >= 3:
            likes, collections, comments = counts[0].text.strip(), counts[1].text.strip(), counts[2].text.strip()
    except Exception:
        pass
    print(f"📌 帖子标题: {title}")
    print(f"📖 帖子内容: {desc}")
    print(f"发布时间：{date_text}")
    print(f"👍 点赞数: {likes} | ⭐ 收藏数: {collections} | 💬 评论数: {comments}")
    return title, desc, likes, collections, comments, date_text


# 📜 爬取所有帖子
def scrape_posts(driver,csvfilename,txtfilename):
    visited_indices = set()  # 已访问的 data-index
    no_new_videos_count = 0  # 计数器：连续 3 次无新视频则停止
    max_scroll_attempts = 1000000000  # 最多滚动 10 次

    for scroll_count in range(max_scroll_attempts):
        print(f"📌 正在获取帖子 (第 {scroll_count+1} 次滚动)")

        # 获取当前可见的帖子
        current_posts = get_visible_posts(driver)
        new_posts = {idx: url for idx, url in current_posts.items() if idx not in visited_indices}

        if new_posts:
            no_new_videos_count = 0  # 重置无新视频计数
            for data_index, post_url in new_posts.items():
                print(f"🔗 访问帖子 {data_index}: {post_url}")
                driver.get(post_url)
                time.sleep(random.uniform(1, 2))  # 等待加载

                title, desc, likes, collections, comments ,date_text= extract_post_info(driver)
                save_to_csv(title, desc,date_text, likes, collections, comments,post_url, csvfilename,txtfilename,buffer_size=10)

                # 记录已访问的帖子
                visited_indices.add(data_index)

                # 返回搜索页面
                driver.back()
                time.sleep(random.uniform(1, 2))  # 等待返回

        else:
            no_new_videos_count += 1
            print(f"⚠️ 无新视频, 已连续 {no_new_videos_count} 次无新视频")

        # **判断是否停止**
        if no_new_videos_count >= 3:
            print("✅ 所有帖子爬取完成，停止爬取！")
            break

        # **向下滚动**
        pyautogui.scroll(-1000)  # 模拟滚动加载新内容
        time.sleep(random.uniform(1, 2))  # 等待新内容加载

    print("✅ 爬取任务完成！")


post_buffer = []
def save_to_csv(title, desc, date_text, likes, collections, comments, URL,csv_filename,txt_filename,buffer_size=20):
    """
    将单个帖子数据写入缓冲区，每累计 buffer_size 条数据就写入 CSV
    :param title: 帖子标题
    :param desc: 帖子描述
    :param date_text: 发布时间
    :param likes: 点赞数
    :param collections: 收藏数
    :param comments: 评论数
    :param URL: 帖子链接
    :param buffer_size: 每多少条数据写入一次
    """
    global post_buffer

    # 将新数据加入缓冲区
    post_buffer.append((title, desc, date_text, likes, collections, comments, URL))

    # 当缓冲区数据达到 buffer_size 时，写入 CSV 和 TXT
    if len(post_buffer) >= buffer_size:
        write_to_csv(csv_filename, txt_filename)

def write_to_csv(csv_filename, txt_filename):
    """将缓冲区的数据写入 CSV 和 TXT，并清空缓冲区"""
    global post_buffer

    if not post_buffer:
        return  # 没有数据就不写入

    # 转换为 DataFrame
    df = pd.DataFrame(post_buffer, columns=["帖子标题", "帖子内容", "发布时间", "点赞数", "收藏数", "评论数", "帖子链接"])

    # 判断文件是否存在，决定是否写入表头
    file_exists = os.path.exists(csv_filename)

    # 追加写入 CSV
    df.to_csv(csv_filename, mode='a', index=False, header=not file_exists, encoding='utf-8-sig')

    # 追加写入 TXT，仅写入 URL
    with open(txt_filename, "a", encoding="utf-8") as txt_file:
        for _, _, _, _, _, _, url in post_buffer:
            txt_file.write(url + "\n")

    print(f"✅ 已写入 {len(post_buffer)} 条数据到 {csv_filename} 和 {txt_filename}")

    # 清空缓冲区
    post_buffer = []

# 🚀 运行程序
if __name__ == "__main__":
    driver,path_cookie = config()
    # **手动完成登录**

    driver = search_keyword(driver,"日本5000元")

    csv_filename = "posts.csv"
    txt_filename = "urls.txt"
    # **开始爬取帖子**
    scrape_posts(driver,csv_filename,txt_filename)
    time.sleep(10000)
    driver.quit()  # 关闭浏览器
