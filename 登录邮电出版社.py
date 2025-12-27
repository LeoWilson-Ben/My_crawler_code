import time
from playwright.sync_api import sync_playwright
from PIL import Image
# 目标网站登录URL
LOGIN_URL = "https://www.ptpress.com.cn/login"


def login(username, password):
    """使用Playwright模拟表单登录并提取验证码图片"""
    with sync_playwright() as p:

        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        try:
            # 打开登录页面
            print("正在打开登录页面...")
            page.goto(LOGIN_URL)
            page.wait_for_load_state("networkidle")  # 等待页面加载完成

            # 等待页面元素加载
            page.wait_for_selector('input[name="username"]', timeout=5000)

            # 定位验证码图片元素
            print("正在查找验证码图片...")
            ver_code_img = page.query_selector(".verCodeImg")

            if ver_code_img:
                # 点击验证码图片刷新（如果需要）
                ver_code_img.click()
                time.sleep(1)  # 等待图片刷新

                # 保存验证码图片
                ver_code_img.screenshot(path="verification_code.png")
                image = Image.open("verification_code.png")
                image.show()

                # 填写登录表单
                page.fill('input[name="username"]', username)
                page.fill('input[name="password"]', password)
                # 等待用户输入验证码
                verification_code = input("请输入验证码: ")


                page.fill('input[name="verifyCode"]', verification_code)

                # 点击登录按钮
                print("正在提交登录表单...")
                page.click("#loginBtn")

                # 等待登录结果
                page.wait_for_timeout(3000)  # 等待3秒

                print(page.content())

                # 判断是否登录成功（根据页面内容判断）
                if "欢迎" in page.content():
                    print("登录成功！")
                    return True
                else:
                    print("登录失败！")
                    return False
            else:
                print("未找到验证码图片元素")
                return False

        except Exception as e:
            print(f"登录过程中出现错误: {e}")
            return False
        finally:
            # 等待用户查看结果后关闭浏览器
            input("按回车键关闭浏览器...")
            browser.close()


if __name__ == "__main__":
    # 请替换为您的实际账号和密码

    USERNAME = ""
    PASSWORD = ""

    print("开始登录人民邮电出版社官网...")
    login_success = login(USERNAME, PASSWORD)

    if login_success:
        print("登录流程已完成！")
    else:
        print("登录失败，请检查账号信息或网站结构是否有变化。")