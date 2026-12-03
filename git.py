import requests

def test_get():
    url = "https://httpbin.org/get"
    # GET 参数：params，自动拼到url后面
    params = {
        "name": "zhangsan",
        "age": 22
    }
    resp = requests.get(url=url, params=params)
    print("状态码：", resp.status_code)
    print("返回内容：")
    print(resp.json())

if __name__ == "__main__":
    test_get()
