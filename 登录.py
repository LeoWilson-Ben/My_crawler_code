import gzip
from io import BytesIO

import requests

cookies = {
    'EPORTAL_COOKIE_OPERATORPWD': '',
    'EPORTAL_COOKIE_SERVER': '',
    'EPORTAL_AUTO_LAND': '',
    'EPORTAL_COOKIE_DOMAIN': '',
    'EPORTAL_COOKIE_SERVER_NAME': '',
    'EPORTAL_COOKIE_USERNAME': '',
    'EPORTAL_COOKIE_PASSWORD': '',
    'EPORTAL_COOKIE_SAVEPASSWORD': 'false',
    'EPORTAL_COOKIE_NEWV': '',
    'EPORTAL_USER_GROUP': '2023%E6%9C%AC%E7%A7%91',
    'JSESSIONID': 'A05B5DB8DFC9D19934CE07669231B161',
}

headers = {
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
    'Connection': 'keep-alive',
    'Referer': 'http://172.16.200.101/eportal/index.jsp?wlanuserip=f94d1255be059576127cc46aa52416fc&wlanacname=00867fbd3fe79d7676e9bd420bb59ec2&ssid=&nasip=6db2277b763eae52d1c7e47ecc292df9&snmpagentip=&mac=8bd6acc81be8a1eed8fe576f904300d1&t=wireless-v2&url=6fa020be86491f8385bf6bfa913bb17151f90b8a4f97f1f2def26bbaf7fc9297bf40c194fca383e7&apmac=&nasid=00867fbd3fe79d7676e9bd420bb59ec2&vid=ebb6a80136b1c6f6&port=6776ec925e015d87&nasportid=feceb12efdeb97ae3bf96b30831349e67f3a46cc74cba804529e6348b1d5e61a9252210d67298d13',
    'Upgrade-Insecure-Requests': '1',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36 Edg/139.0.0.0',
    # 'Cookie': 'EPORTAL_COOKIE_OPERATORPWD=; EPORTAL_COOKIE_SERVER=; EPORTAL_AUTO_LAND=; EPORTAL_COOKIE_DOMAIN=; EPORTAL_COOKIE_SERVER_NAME=; EPORTAL_COOKIE_USERNAME=; EPORTAL_COOKIE_PASSWORD=; EPORTAL_COOKIE_SAVEPASSWORD=false; EPORTAL_COOKIE_NEWV=; EPORTAL_USER_GROUP=2023%E6%9C%AC%E7%A7%91; JSESSIONID=A05B5DB8DFC9D19934CE07669231B161',
}

params = {
    'userIndex': '36646232323737623736336561653532643163376534376563633239326466395f31302e3231392e36332e33315f32303233313430303139333734',
    'keepaliveInterval': '0',
}

response = requests.get('http://172.16.200.101/eportal/success.jsp', params=params, cookies=cookies, headers=headers, verify=False)


decompressed_data = gzip.GzipFile(fileobj=BytesIO(response.content)).read()
content = decompressed_data.decode("gbk", errors="replace")

print(content)