import os
import json
import requests
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

API_KEY = os.getenv("DEEPSEEK_API_KEY")
API_URL = os.getenv("DEEPSEEK_API_URL")
MODEL_NAME = os.getenv("DEEPSEEK_MODEL")

# ---------------------- 清洗函数 ----------------------
def clean_inquiry(text: str):
    """外贸询盘清洗 + 提取邮箱、电话"""
    # 这里你后面可以继续扩展正则，提取国家、产品关键词
    return {
        "raw_text": text,
        "clean_text": text.replace("\n", " ").strip()
    }

# ---------------------- 调用大模型函数（增加超时、异常） ----------------------
def call_llm(content: str):
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": MODEL_NAME,
        "messages": [
            {
                "role": "system",
                "content": "你是外贸助理，帮我分析询盘，输出结构化总结：客户姓名、联系方式、意向产品、需求、备注。"
            },
            {
                "role": "user",
                "content": content
            }
        ],
        "temperature": 0.3
    }
    try:
        resp = requests.post(
            API_URL,
            headers=headers,
            json=payload,
            timeout=15  # 15秒超时，防止卡死
        )
        resp.raise_for_status()  # 状态码4xx/5xx直接抛异常
        return resp.json()
    except requests.exceptions.Timeout:
        return {"error": "请求超时"}
    except requests.exceptions.ConnectionError:
        return {"error": "网络连接失败，无法访问API"}
    except requests.exceptions.HTTPError as e:
        return {"error": f"HTTP错误：{e}"}
    except Exception as e:
        return {"error": f"未知异常：{str(e)}"}

# ---------------------- 批量读取文件夹 ----------------------
def load_inquiry_files(folder_path: str):
    all_texts = []
    if not os.path.exists(folder_path):
        os.makedirs(folder_path)
        return all_texts
    for fname in os.listdir(folder_path):
        if fname.lower().endswith(".txt"):
            full_path = os.path.join(folder_path, fname)
            with open(full_path, "r", encoding="utf-8") as f:
                text = f.read()
                all_texts.append({"file": fname, "text": text})
    return all_texts

# ---------------------- 主流程 ----------------------
if __name__ == "__main__":
    inquiry_folder = "inquiries"
    file_list = load_inquiry_files(inquiry_folder)
    final_result = []

    if not file_list:
        print(f"【提示】在 {inquiry_folder} 文件夹放入 .txt 询盘文件再运行！")
        # 兜底测试文本
        test_text = """
        Hi seller,
        I am interested in your folding umbrella.
        My email: mark123@gmail.com
        My phone: +1 333-444-5555
        Please send me your best price and MOQ.
        Unsubscribe if you don't want our mail.
        Best regards
        Mark
        """
        file_list.append({"file": "test_demo", "text": test_text})

    for item in file_list:
        print(f"\n==== 处理文件：{item['file']} ====")
        clean_data = clean_inquiry(item["text"])
        llm_resp = call_llm(clean_data["clean_text"])

        if "error" in llm_resp:
            print(f"❌ 失败：{llm_resp['error']}")
            final_result.append({
                "file": item["file"],
                "status": "fail",
                "msg": llm_resp["error"]
            })
        else:
            answer = llm_resp["choices"][0]["message"]["content"]
            print("✅ 模型输出：")
            print(answer)
            final_result.append({
                "file": item["file"],
                "status": "ok",
                "summary": answer
            })

    # 保存全部结果到 json
    with open("result.json", "w", encoding="utf-8") as f:
        json.dump(final_result, f, ensure_ascii=False, indent=2)
    print("\n✅ 全部处理完成，结果保存到 result.json")
