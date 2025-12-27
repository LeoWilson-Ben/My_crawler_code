from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time

# 初始化 WebDriver
driver = webdriver.Edge()

try:
    # 打开网页
    driver.get('https://www.amazon.com/ap/signin?openid.pape.max_auth_age=900&openid.return_to=https%3A%2F%2Fwww.amazon.com%2Fgp%2Fyourstore%2Fhome%3Fpath%3D%252Fgp%252Fyourstore%252Fhome%26useRedirectOnSuccess%3D1%26signIn%3D1%26action%3Dsign-out%26ref_%3Dnav_AccountFlyout_signout&openid.assoc_handle=usflex&openid.mode=checkid_setup&openid.ns=http%3A%2F%2Fspecs.openid.net%2Fauth%2F2.0')

    # 等待页面加载
    time.sleep(5)
    input("人机验证通过按回车")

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

finally:
    # 关闭浏览器
    driver.quit()