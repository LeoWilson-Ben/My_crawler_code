import os
import json
from playwright.sync_api import sync_playwright
import random
import time

def human_like_scroll_and_wait(page):
    page.mouse.move(random.randint(200, 500), random.randint(200, 800))
    page.keyboard.press("PageDown")
    time.sleep(random.uniform(2, 5))

COOKIE_FILE = "xueqiu_cookies.json"
HOMEPAGE = "https://xueqiu.com/"
PORTFOLIO_URL = "https://xueqiu.com/k?q=ZH011875#/portfolio"

def save_cookie(context):
    cookies = context.cookies()
    with open(COOKIE_FILE, "w", encoding="utf-8") as f:
        json.dump(cookies, f, indent=2, ensure_ascii=False)
    print("✅ Cookie 已保存到", COOKIE_FILE)

def load_cookie(context):
    with open(COOKIE_FILE, encoding="utf-8") as f:
        cookies = json.load(f)
    context.add_cookies(cookies)
    print("✅ Cookie 已加载")

def is_logged_in(page):
    try:
        page.wait_for_selector("#side_user_name", timeout=5000)
        username = page.inner_text("#side_user_name")
        print("👋 当前已登录用户：", username)
        return True
    except:
        print("❌ 未检测到登录状态")
        return False

def get_sub_links(page):
    page.wait_for_selector("table.search__portfilio__bd")
    rows = page.query_selector_all("table.search__portfilio__bd tr")
    links = []
    for idx, row in enumerate(rows[1:], start=2):  # 跳过表头
        first_td = row.query_selector("td")
        if first_td:
            a_tag = first_td.query_selector("a")
            if a_tag:
                href = a_tag.get_attribute("href")
                full_url = f"https://xueqiu.com{href}"
                links.append(full_url)
                print(f"第{idx}行链接：{full_url}")
    print(f"✅ 共提取 {len(links)} 个子组合链接\n")
    return links

def parse_subpage(page):
    page.wait_for_selector(".cube-title")
    spans = page.query_selector_all(".cube-title span")
    title1 = spans[0].inner_text().strip() if len(spans) > 0 else ""
    title2 = spans[1].inner_text().strip() if len(spans) > 1 else ""
    print(f"组合名称：{title1}")
    print(f"更新时间：{title2}")

    ul = page.query_selector(".cube-blockmain ul")
    if not ul:
        print("⚠️ 未找到最新调仓列表")
        return []

    links = ul.query_selector_all("a")
    latest_trades = []
    for a in links:
        li = a.query_selector("li")
        if not li:
            continue
        name = li.query_selector(".name span:nth-child(1)").inner_text().strip()
        code = li.query_selector(".name span:nth-child(2)").inner_text().strip()
        price = li.query_selector(".center").inner_text().strip()
        right_spans = li.query_selector_all(".right span")
        pct1 = right_spans[0].inner_text().strip() if len(right_spans) > 0 else ""
        pct2 = right_spans[2].inner_text().strip() if len(right_spans) > 2 else ""

        latest_trades.append({
            "name": name,
            "code": code,
            "price": price,
            "pct1": pct1,
            "pct2": pct2,
        })

    print("最新调仓：")
    for trade in latest_trades:
        print(trade)
    print("-" * 40)
    return latest_trades

def main():
    with sync_playwright() as p:
        # 第一步：有cookie就加载，无cookie则登录保存
        if os.path.exists(COOKIE_FILE):
            # 直接用无头浏览器复用cookie
            browser = p.chromium.launch(headless=True)
            context = browser.new_context()
            page = context.new_page()
            load_cookie(context)
            page.goto(HOMEPAGE)
            page.wait_for_selector("body")
            if not is_logged_in(page):
                print("⚠️ Cookie失效，需重新登录")
                browser.close()
                # 重新用有头浏览器登录
                browser = p.chromium.launch(headless=False)
                context = browser.new_context()
                page = context.new_page()
                page.goto(HOMEPAGE)
                input("请登录后按回车保存cookie...")
                save_cookie(context)
        else:
            # 无cookie，先显示浏览器手动登录
            browser = p.chromium.launch(headless=False)
            context = browser.new_context()
            page = context.new_page()
            page.goto(HOMEPAGE)
            input("请登录后按回车保存cookie...")
            save_cookie(context)

        # 第二步：关闭第一浏览器，启动新浏览器无头模式做爬取
        browser.close()

        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        load_cookie(context)
        page = context.new_page()

        page.goto(HOMEPAGE)
        human_like_scroll_and_wait(page)

        # 你的爬虫代码（访问组合页、子组合页等）
        page.goto(PORTFOLIO_URL)
        page.wait_for_selector("body")

        human_like_scroll_and_wait(page)


        # 继续执行抓数据逻辑...
        # 获取所有子组合链接
        sub_links = get_sub_links(page)

        # 依次访问子组合，解析数据
        for url in sub_links:
            human_like_scroll_and_wait(page)
            print(f"\n🔗 正在访问子组合页面：{url}")
            page.goto(url)

            try:
                parse_subpage(page)
            except Exception as e:
                print(f"⚠️ 解析出错: {e}")

        browser.close()


if __name__ == "__main__":
    main()
