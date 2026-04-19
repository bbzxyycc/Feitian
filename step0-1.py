## 这是相对于step0.py的简化版代码，去掉了冗余的模型选择和错误处理逻辑，直接使用第一个可用的模型进行请求。适合已经熟悉基本 API 调用流程的用户，追求代码简洁和效率。
## 注意：请勿直接使用这版代码中的 API key，应该在 .env 文件或环境变量中设置自己的 OPENROUTER_API_KEY。
## 这版代码的核心逻辑是：加载环境变量 -> 获取 API key -> 定义模型列表 -> 发送请求并打印结果。没有复杂的模型选择和错误处理，适合快速上手和测试 API。
## 使用的环境是/Users/zxyycc/miniconda3/bin/python 

import os
import requests


def load_env():
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    if not os.path.exists(env_path):
        return

    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


load_env()
api_key = os.getenv("OPENROUTER_API_KEY")
if not api_key:
    raise EnvironmentError("请先在 .env 或环境变量中设置 OPENROUTER_API_KEY")

models = [
    "openrouter/free",
    "qwen/qwen3-coder:free",
    "google/gemma-4-31b-it:free",
    "google/gemma-4-26b-a4b-it:free",
]

for model in models:
    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": model,
            "messages": [{"role": "user", "content": "你好!"}],
        },
        timeout=60,
    )

    if response.ok:
        print(f"最终使用模型：{model}")
        print(response.json()["choices"][0]["message"]["content"])
        break
else:
    raise RuntimeError(f"请求失败：{response.status_code} {response.text}")
