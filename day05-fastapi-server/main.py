from fastapi import FastAPI
from pydantic import BaseModel, ValidationError
from typing import Optional
import requests
from dotenv import load_dotenv
import os
import json

load_dotenv()
API_KEY = os.getenv("LLM_API_KEY")
BASE_URL = os.getenv("LLM_BASE_URL")

app = FastAPI(title="外贸询盘解析服务")

# 请求入参：用户提交询盘原文
class InquiryText(BaseModel):
    content: str

# 大模型输出校验模型
class InquiryResult(BaseModel):
    customer_name: Optional[str]
    country: Optional[str]
    product: Optional[str]
    quantity: Optional[str]
    budget: Optional[str]
    contact: Optional[str]
    remark: Optional[str]


@app.post("/parse_inquiry")
def parse_inquiry(inquiry: InquiryText):
    system_prompt = """
你是外贸询盘解析助手。
任务：从客户询盘原文提取下面字段：客户名称、国家、想要采购产品、数量、预算、联系方式、其他备注。
要求：
1. 只返回标准 JSON，不要输出任何解释、说明、额外文字。
2. 提取不到的字段值填 null。
JSON 字段固定：customer_name, country, product, quantity, budget, contact, remark
"""

    payload ={
        "model": "deepseek-flash",
        "messages":[
            {"role":"system","content":system_prompt},
            {"role":"user","content":inquiry.content}
        ],
        "temperature": 0.2
    }
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    try:
        resp = requests.post(BASE_URL, json=payload, headers=headers, timeout=30)
        resp.raise_for_status()
        llm_result = resp.json()
        parsed_text = llm_result["choices"][0]["message"]["content"]

        raw_data = json.loads(parsed_text)
        final_data = InquiryResult(**raw_data)

        return {"code": 200, "msg": "success", "data": final_data.model_dump()}

    except json.JSONDecodeError:
        return {"code": 400, "msg": "大模型返回内容不是合法JSON"}
    except ValidationError as e:
        return {"code": 400, "msg": f"数据格式校验失败：{str(e)}"}
    except requests.exceptions.Timeout:
        return {"code": 500, "msg": "请求大模型超时"}
    except requests.exceptions.HTTPError as e:
        return {"code": 500, "msg": f"大模型接口报错：{e}"}
    except Exception as e:
        return {"code": 500, "msg": f"服务异常：{str(e)}"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
