import requests

def test_post():
    url = "https://httpbin.org/post"
    # 请求头，大模型接口必备 Content-Type: application/json
    headers = {
        "Content-Type": "application/json"
    }
    # payload 请求体，对应你之前写的messages
    payload = {
        "name": "lisi",
        "hobby": ["python", "git"]
    }
    resp = requests.post(url=url, headers=headers, json=payload)
    print("状态码：", resp.status_code)
    print("返回内容：")
    print(resp.json())

if __name__ == "__main__":
    test_post()
