from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time
import threading

# 定义一个函数来执行登录和搜索操作
def login_and_search(thread_id):
    try:
        # 初始化 WebDriver
        driver = webdriver.Edge()

        # 打开网页
        driver.get('https://www.amazon.com/ap/signin?openid.pape.max_auth_age=900&openid.return_to=https%3A%2F%2Fwww.amazon.com%2Fgp%2Fyourstore%2Fhome%3Fpath%3D%252Fgp%252Fyourstore%252Fhome%26useRedirectOnSuccess%3D1%26signIn%3D1%26action%3Dsign-out%26ref_%3Dnav_AccountFlyout_signout&openid.assoc_handle=usflex&openid.mode=checkid_setup&openid.ns=http%3A%2F%2Fspecs.openid.net%2Fauth%2F2.0')

        # 等待页面加载
        time.sleep(5)
        print(f"Thread {thread_id}: 等待人机验证")
        input(f"Thread {thread_id}: 人机验证通过按回车")

        # 找到邮箱输入框并输入邮箱
        email_input = driver.find_element(By.ID, 'ap_email')
        email_input.send_keys('2985869209@qq.com')

        # 点击“Continue”按钮
        continue_button = driver.find_element(By.ID, 'continue')
        continue_button.click()

        # 等待页面加载
        time.sleep(5)

        # 找到密码输入框并输入密码
        password_input = driver.find_element(By.ID, 'ap_password')
        password_input.send_keys('9u3ECL38ra:Q.!f')  # 替换为您的密码

        # 点击登录按钮
        sign_in_button = driver.find_element(By.ID, 'signInSubmit')
        sign_in_button.click()

        # 等待页面加载
        time.sleep(10)

        # 找到搜索框并输入“运动”
        search_input = driver.find_element(By.ID, 'twotabsearchtextbox')
        search_input.send_keys('运动')

        # 点击搜索按钮
        search_button = driver.find_element(By.ID, 'nav-search-submit-button')
        search_button.click()

        # 等待搜索结果加载
        time.sleep(10)

        print(f"Thread {thread_id}: 操作完成")

    finally:
        # 关闭浏览器
        driver.quit()

# 定义线程数量
num_threads = 3  # 可以根据需要调整线程数量

# 创建并启动线程
threads = []
for i in range(num_threads):
    thread = threading.Thread(target=login_and_search, args=(i,))
    threads.append(thread)
    thread.start()

# 等待所有线程完成
for thread in threads:
    thread.join()

print("所有线程已执行完毕")

