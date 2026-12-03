import re

def clean_inquiry_text(raw_text: str):
    # 1. 统一换行，去掉连续空行、多余空格
    text = re.sub(r'\s+', ' ', raw_text).strip()

    # 2. 正则提取邮箱
    email_pattern = re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}')
    email_list = email_pattern.findall(text)
    email = email_list[0] if email_list else "未找到邮箱"

    # 3. 简单清洗正文：去掉常见垃圾词（广告、免责语句，你后面可以自己扩充）
    garbage_words = ["unsubscribe", "click here", "this is an advertisement"]
    for word in garbage_words:
        text = text.lower().replace(word, "")

    result = {
        "email": email,
        "clean_content": text
    }
    return result


if __name__ == "__main__":
    # 模拟一条杂乱的外贸原始询盘（脏数据）
    raw_inquiry = """
    Hi seller,

    I want to ask about your umbrella product.
    My email: buyer001@gmail.com

    Please send me your price list.
    Unsubscribe if you don't want our mail.



    Best regards
    Tom
    """
    res = clean_inquiry_text(raw_inquiry)
    print("==== 清洗结果 ====")
    print(f"提取邮箱：{res['email']}")
    print(f"清洗后正文：{res['clean_content']}")
