## 这版相对于step0-1让对话可以多轮进行，并且增加了记忆，messages列表会记录用户和助手的对话内容，后续请求会携带完整的对话历史。模型选择方面，优先使用当前模型，如果当前模型不可用则依次尝试其他模型，直到成功为止。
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


def send_chat(api_key, model, messages):
    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={"model": model, "messages": messages},
        timeout=60,
    )
    return response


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

messages = []
current_model = None

while True:
    user_input = input("\n你: ").strip()
    if user_input.lower() in {"exit", "quit"}:
        print("对话结束。")
        break
    if not user_input:
        continue

    messages.append({"role": "user", "content": user_input})
    tried_models = ([current_model] if current_model else []) + models

    for model in tried_models:
        if not model:
            continue

        response = send_chat(api_key, model, messages)
        if response.ok:
            assistant_text = response.json()["choices"][0]["message"]["content"]
            current_model = model
            print(f"\n模型: {model}")
            print(f"助手: {assistant_text}")
            messages.append({"role": "assistant", "content": assistant_text})
            break
    else:
        messages.pop()
        raise RuntimeError(f"请求失败：{response.status_code} {response.text}")
