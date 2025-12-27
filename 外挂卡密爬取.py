import requests
import urllib3

# 抑制不安全请求的警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
cookies = {
    'PHPSESSID': 'pvpehka33rogub9hks4me42kh3',
    'mysid': '47b617bb8c984f19898df3697bb1529a',
    'counter': '1',
}

headers = {
    'Accept': 'application/json, text/javascript, */*; q=0.01',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
    'Connection': 'keep-alive',
    'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
    'Origin': 'https://canoe.aoyu.cn.com',
    'Referer': 'https://canoe.aoyu.cn.com/',
    'Sec-Fetch-Dest': 'empty',
    'Sec-Fetch-Mode': 'cors',
    'Sec-Fetch-Site': 'same-origin',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36 Edg/136.0.0.0',
    'X-Requested-With': 'XMLHttpRequest',
    'sec-ch-ua': '"Chromium";v="136", "Microsoft Edge";v="136", "Not.A/Brand";v="99"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
    # 'Cookie': 'PHPSESSID=pvpehka33rogub9hks4me42kh3; mysid=47b617bb8c984f19898df3697bb1529a; counter=1',
}

params = {
    'act': 'query',
}

data = {
    'type': '0',
    'qq': '110',
    'page': '1',
}

response = requests.post(
    'https://canoe.aoyu.cn.com/ajax.php',
    params=params,
    cookies=cookies,
    headers=headers,
    data=data,
    verify=False,
)


# print(response.json())
data_dict = response.json()
# 提取关键信息并格式化输出
print("提取关键信息并格式化输出：")
for item in data_dict['data']:
    print(f"名称: {item['name']}")
    print(f"购买时间: {item['addtime']}")
    if '<br/>' in str(item['result']):
        print(f"卡密: {item['result'].replace('<br/>', '')}")
    else:
        print(f"卡密: {item['result']}")
    print("-" * 30)
