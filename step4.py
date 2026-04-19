## 这版就是为了解决 step3.py 里面模型可能不知道该用什么命令来完成任务的情况。通过写一个 skill 来告诉模型在这个任务场景下要用这个命令，来提升模型的能力。
## 所以加了个skill，
## 其实命令是有点危险的，如果权限过大可能会被恶意利用，所以在写skill的时候要注意限制命令的范围和权限，最好只允许执行一些安全的命令或者在受限的环境中执行。
## 我们的世界是否已经足够的命令化，接口化了，openclaw 的出现就是可以促进这个趋势的，未来可能很多服务和功能都可以通过命令行接口来调用了，这样智能助手就可以更方便地集成各种功能了
##后续可改进，在本地启动一个HTTP服务来接收用户的输入，再弄个漂亮的前端界面来展示对话和命令执行结果，这样就更像一个真正的智能助手了。
import os
import subprocess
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


def read_prompt_file(filename):
    path = os.path.join(os.path.dirname(__file__), filename)
    with open(path, "r", encoding="utf-8") as f:
        return f.read().strip()


def send_chat(api_key, model, messages):
    return requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={"model": model, "messages": messages},
        timeout=60,
    )


def ask_model(api_key, models, messages, current_model):
    tried_models = ([current_model] if current_model else []) + models

    for model in tried_models:
        if not model:
            continue

        response = send_chat(api_key, model, messages)
        if response.ok:
            reply = response.json()["choices"][0]["message"]["content"].strip()
            return model, reply

    raise RuntimeError(f"请求失败：{response.status_code} {response.text}")


def run_command(command):
    result = subprocess.run(
        command,
        shell=True,
        capture_output=True,
        text=True,
        cwd=os.path.dirname(__file__),
    )
    output = ((result.stdout or "") + (result.stderr or "")).strip() or "(无输出)"
    return f"退出码: {result.returncode}\n输出:\n{output}"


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
current_model = None
system_prompt = read_prompt_file("Agent.md") + "\n\n" + read_prompt_file("SKILL.md")

while True:
    user_input = input("\n你: ").strip()
    if user_input.lower() in {"exit", "quit"}:
        print("对话结束。")
        break
    if not user_input:
        continue

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_input},
    ]

    for _ in range(8):
        current_model, reply = ask_model(api_key, models, messages, current_model)

        if reply.startswith("完成:"):
            print(f"\n模型: {current_model}")
            print(f"助手: {reply.split('完成:', 1)[1].strip()}")
            break

        if reply.startswith("命令:"):
            command = reply.split("命令:", 1)[1].strip()
            print(f"\n模型: {current_model}")
            print(f"命令: {command}")
            command_result = run_command(command)
            messages.append({"role": "assistant", "content": reply})
            messages.append({"role": "user", "content": f"命令执行结果:\n{command_result}"})
            continue

        print(f"\n模型: {current_model}")
        print(f"助手: {reply}")
        break
    else:
        print("\n助手: 循环次数已达上限，请重新描述任务。")
