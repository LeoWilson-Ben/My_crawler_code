# -*- coding: utf-8 -*-
"""
小红书评论爬虫脚本
功能：自动化登录->保存Cookies->多帖子评论采集->多格式保存
依赖：Selenium自动化 + Pandas数据处理 + pyautogui模拟滚动
作者：无
日期：2025.3.7
"""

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


# 🌐 浏览器初始化模块
def init_driver():
    """初始化Edge浏览器驱动"""
    driver = webdriver.Edge()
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
    time.sleep(random.uniform(25, 28))  # 随机等待防止被检测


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


# 📝 内容提取模块
def extract_post_info(driver):
    """提取帖子标题和正文内容"""
    title, desc = "", ""

    # 标题提取（使用CSS选择器）
    try:
        title = driver.find_element(By.CSS_SELECTOR, "div#detail-title").text
        print(f"📌 帖子标题: {title}")
    except Exception:
        print("❌ 未找到帖子标题")

    # 正文内容提取（处理可能的样式嵌套）
    try:
        desc_element = driver.find_element(By.CSS_SELECTOR, "div#detail-desc span.note-text")
        desc = desc_element.text.strip()
        print(f"📖 帖子内容: {desc}")
    except Exception:
        print("❌ 未找到帖子内容")

    return title, desc


# 🖱 交互模拟模块
mouse_hovered = False  # 全局状态标识
def scroll_comments(driver, comment_section):
    """模拟鼠标滚动加载更多评论（使用pyautogui实现真实滚动）"""
    global mouse_hovered
    if not mouse_hovered:
        # 首次悬停激活评论区域
        ActionChains(driver).move_to_element(comment_section).perform()
        mouse_hovered = True

    # 随机滚动10次加载分页
    for _ in range(10):
        pyautogui.scroll(-500)  # 负数表示向下滚动
        time.sleep(random.uniform(0.87, 1))  # 随机间隔防检测


# 💾 数据采集与存储模块
def get_comments(driver, comment_section):
    """采集所有评论数据（使用集合去重）"""
    comments_data = set()  # 使用集合避免重复数据

    while True:
        old_count = len(comments_data)

        # 使用XPath定位评论元素
        parent_comments = driver.find_elements(By.CLASS_NAME, "parent-comment")
        for comment in parent_comments:
            try:
                # 提取用户名、内容和元数据
                username = comment.find_element(By.XPATH, './/*[@class="comment-item"]/div/div[2]/div[1]/div[1]/a').text
                content = comment.find_element(By.XPATH, './/*[@class="comment-item"]/div/div[2]/div[2]/span/span').text
                time_location = comment.find_element(By.XPATH,
                                                     './/*[@class="comment-item"]/div/div[2]/div[3]/div[1]').text
                comments_data.add((username, content, time_location))
            except Exception:
                print("⚠️ 解析评论出错，跳过该评论")

        # 滚动加载更多评论
        scroll_comments(driver, comment_section)
        time.sleep(2)  # 等待新评论加载

        # 终止条件：连续两次获取数量相同
        if len(comments_data) == old_count:
            print("✅ 所有评论已加载完毕！")
            break

    return comments_data


def save_comments_with_header(filename, title, post_content, comments_data, file_format="csv"):
    """
    保存数据并添加标题头和内容头
    支持格式：csv/excel/json（默认csv）
    """
    # 构造标题行和内容行
    title_row = [[title, "", ""]]
    post_content_row = [[post_content, "", ""]]
    header_row = [["用户名", "评论", "时间地点"]]

    # 拼接DataFrame
    df = pd.concat([
        pd.DataFrame(title_row),
        pd.DataFrame(post_content_row),
        pd.DataFrame(header_row),
        pd.DataFrame(comments_data, columns=["用户名", "评论", "时间地点"])
    ], ignore_index=True)

    # 根据格式保存文件
    if file_format == "csv":
        df.to_csv(filename, index=False, header=True, encoding="utf-8-sig", quoting=1)
    elif file_format == "excel":
        df.to_excel(filename, index=False, header=True)
    elif file_format == "json":
        df.to_json(filename, orient="records", force_ascii=False, indent=4)
    else:
        print("❌ 不支持的文件格式！")

    print(f"✅ 评论数据已保存到 {filename}")


# ⚙️ 配置模块
def config():
    """初始化配置并完成首次登录"""
    driver = init_driver()
    open_homepage(driver, "https://www.xiaohongshu.com")
    click_login_button(driver)
    wait_for_manual_login()
    return driver, "xiaohongshu_cookies.json"


def read_txt_URL(file_path):
    """从文本文件读取URL列表（自动去除换行符）"""
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            return [line.strip() for line in file.readlines()]
    except Exception as e:
        print(f"❌ 读取文件失败: {e}")
        return []


# 辅助函数（main逻辑）
def main(driver, cookies_path, URL, i):
    """单个帖子的采集流程"""
    save_cookies(driver, cookies_path)
    load_cookies(driver, cookies_path)
    driver.get(URL)
    print(f"🎥 正在采集：{URL}")

    title, desc = extract_post_info(driver)
    comment_section = driver.find_element(By.CLASS_NAME, "parent-comment")
    comments_data = get_comments(driver, comment_section)

    save_comments_with_header(f"comments_with_header{i}.csv", title, desc, comments_data)

# 🚀 主程序流程
if __name__ == "__main__":
    # 初始化浏览器并登录
    driver, cookies_path = config()

    # 读取待采集的URL列表
    URL_list = read_txt_URL('网址.txt')

    print(f"📋 共找到 {len(URL_list)} 个待采集链接")

    # 遍历采集每个帖子
    for i, url in enumerate(URL_list, 1):
        print(f"\n🔍 正在处理第 {i}/{len(URL_list)} 个视频...")
        main(driver, cookies_path, url, i)

    # 退出程序
    input("🔹 按 Enter 退出程序...")
    driver.quit()
    print("🎉 程序执行完毕！")
