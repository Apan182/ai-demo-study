# 导入requests库，用来发送http请求
import requests

# 目标接口地址
url = 'http://httpbin.org/post'

# 请求头，声明传输的是json
headers = {
    "Content-Type": "application/json"
}

# 请求体，字典，之后传给大模型的prompt就写在这里
payload = {
    "msg":"今天进行大模型的学习",
    "temperature":0.7
}

# 发送POST请求
resp = requests.post(url, headers=headers, json=payload)

# 打印状态码
print("状态码：", resp.status_code)
# 打印返回的json数据，自动转成python字典
print("返回结果：", resp.json())