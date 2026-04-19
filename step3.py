## 这版是向 Agent 跨步，其实就是加了个系统提示词规范模型回复格式，并且把每轮交互改成了一个循环：模型回复命令就执行并回传结果，直到模型回复完成或者不规范的内容才结束。
## 请在终端输入： /Users/zxyycc/miniconda3/bin/python /Users/zxyycc/Desktop/study/feitian/step1.py
## 把 step3.py 改成双层循环：外层收用户输入，内层让模型反复“想一步”。它只能返回 命令: ... 或 完成: ...，命令就执行并把结果回传；一旦不是命令，或者明确 完成:，就结束这一轮并回复用户。
## 帮我写一个 hello.txt，内容是 hellokitty,放在/Users/zxyycc/Desktop/study/feitian
##但是下载视频的那个需要系统提前下载yt-dlp工具，并且命令行里能直接调用yt-dlp，才能成功执行下载命令。你可以先试试在命令行里输入 yt-dlp --version 看看能不能正确显示版本号，如果不行就需要先安装 yt-dlp。
## 厉害的是 yt-dlp 命令本身，和大模型知道这个命令
## 当然有的时候大模型不知道该用什么命令来完成任务，可以写个 skil 告诉它这个任务场景要用这个命令
import os
import subprocess
import requests


SYSTEM_PROMPT = """
你是一个可以调用命令行的助理。面对用户任务时，你必须只用下面两种格式之一回复，不能输出其他任何内容：

1. 如果你认为下一步需要执行命令，请输出：
命令: <具体命令>

2. 如果你已经可以直接回复用户，请输出：
完成: <给用户的最终回复>

要求：
- 每次只能输出一条命令。
- 不要解释，不要使用代码块，不要添加多余前后缀。
- 如果命令执行结果已经足够完成任务，就输出“完成: ...”。
""".strip()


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
    output = (result.stdout or "") + (result.stderr or "")
    output = output.strip() or "(无输出)"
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

while True:
    user_input = input("\n你: ").strip()
    if user_input.lower() in {"exit", "quit"}:
        print("对话结束。")
        break
    if not user_input:
        continue

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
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
