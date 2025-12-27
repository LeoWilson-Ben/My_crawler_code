import os
import csv
import re
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def save_results(results, filename="公示结果11.csv", write_header=False):
    mode = 'w' if write_header else 'a'
    with open(filename, mode, newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["title", "people"])
        if write_header:
            writer.writeheader()
        writer.writerows(results)
    print(f"💾 已保存 {len(results)} 条数据到 {filename}")


def main():
    driver = webdriver.Chrome()
    wait = WebDriverWait(driver, 10)
    results = []
    filename = "公示结果.csv"

    # 启动时删掉旧文件，避免追加混乱
    if os.path.exists(filename):
        os.remove(filename)

    try:
        driver.get("https://www.shggzy.com/")
        driver.set_window_size(1280, 760)
        wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="header"]/div[1]/div/ul/li[2]/a'))).click()
        wait.until(
            EC.element_to_be_clickable((By.XPATH, '//*[@id="content"]/div/div/div/div[2]/div[1]/ul/li[4]'))).click()

        page = 1
        while True:
            print(f"📄 当前第 {page} 页")

            for i in range(1, 11):
                item_xpath = f'//*[@id="allList"]/ul/li[{i}]/span[2]'
                try:
                    wait.until(EC.presence_of_element_located((By.XPATH, item_xpath)))
                    driver.execute_script("arguments[0].scrollIntoView(true);",
                                          driver.find_element(By.XPATH, item_xpath))
                    wait.until(EC.element_to_be_clickable((By.XPATH, item_xpath))).click()

                    all_tabs = driver.window_handles
                    if len(all_tabs) > 1:
                        driver.switch_to.window(all_tabs[-1])

                    title_xpath = '//ul[contains(@class, "table_1_ul")]/li[contains(text(), "公示标题")]/following-sibling::li[1]'
                    content_xpath = '//ul[contains(@class, "table_1_ulContent")]/li[contains(text(), "公示内容")]/following-sibling::li[1]'

                    title = wait.until(EC.presence_of_element_located((By.XPATH, title_xpath))).text.strip()
                    content = wait.until(EC.presence_of_element_located((By.XPATH, content_xpath))).text.strip()

                    pattern = r"评标委员会：(.+?)，定标原因及依据"
                    match = re.search(pattern, content)

                    if match:
                        people = match.group(1).strip()
                        results.append({"title": title, "people": people})
                        print(f"✅ 第{(page - 1) * 10 + i}条提取成功")
                    else:
                        print(f"⚠️ 第{(page - 1) * 10 + i}条未找到指定评标委员会信息")

                    # 保存逻辑：每10条保存一次
                    if len(results) >= 10:
                        save_results(results, filename, write_header=(page == 1 and i <= 10))
                        results.clear()

                    # 返回或关闭标签
                    if len(all_tabs) > 1:
                        driver.close()
                        driver.switch_to.window(all_tabs[0])
                    else:
                        driver.back()

                    time.sleep(1)

                except Exception as e:
                    print(f"⚠️ 第{(page - 1) * 10 + i}条抓取失败：{e}")
                    all_tabs = driver.window_handles
                    if len(all_tabs) > 1:
                        driver.close()
                        driver.switch_to.window(all_tabs[0])
                    else:
                        driver.back()
                    continue

            # 翻页
            try:
                next_button = wait.until(EC.element_to_be_clickable((By.XPATH, '//a[text()="下一页"]')))
                next_button.click()
                page += 1
                time.sleep(2)
            except:
                print("✅ 没有下一页，爬取结束")
                break

        # 结束前保存剩余数据
        if results:
            save_results(results, filename, write_header=(page == 1))
            results.clear()

    finally:
        driver.quit()


if __name__ == "__main__":
    main()
