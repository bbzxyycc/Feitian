## 这版代码是长长的冗余版代码，包含了很多模型选择和错误处理的逻辑，适合初学者理解和学习如何与 OpenRouter API 交互。后续版本会逐步简化代码，去掉冗余部分，最终形成一个简洁高效的版本。
## 注意：请勿直接使用这版代码中的 API key，应该在 .env 文件或环境变量中设置自己的 OPENROUTER_API_KEY。
import os
import time
import requests


BASE_URL = "https://openrouter.ai/api/v1"


def load_env_file():
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    if not os.path.exists(env_path):
        return

    with open(env_path, "r", encoding="utf-8") as f:
        for raw_line in f:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue

            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value


def get_headers(api_key):
    return {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }


def list_models(api_key):
    response = requests.get(
        f"{BASE_URL}/models",
        headers=get_headers(api_key),
        timeout=30,
    )
    response.raise_for_status()
    data = response.json()
    return data.get("data", [])


def send_chat(api_key, model_id, messages):
    response = requests.post(
        f"{BASE_URL}/chat/completions",
        headers=get_headers(api_key),
        json={
            "model": model_id,
            "messages": messages,
        },
        timeout=60,
    )
    try:
        response.raise_for_status()
    except requests.HTTPError as exc:
        detail = response.text.strip()
        if detail:
            raise requests.HTTPError(
                f"{exc} | response: {detail}",
                response=response,
            ) from exc
        raise
    return response.json()


def pick_model(requested_model, available_ids):
    if requested_model in available_ids:
        return requested_model

    preferred_models = [
        "openrouter/auto",
        "openrouter/free",
        "qwen/qwen3-coder:free",
        "google/gemma-4-31b-it:free",
        "google/gemma-4-26b-a4b-it:free",
    ]

    for model_id in preferred_models:
        if model_id in available_ids:
            return model_id

    for model_id in available_ids:
        if model_id.endswith(":free"):
            return model_id

    return available_ids[0] if available_ids else None


def build_candidate_models(requested_model, available_ids):
    candidates = []

    def add(model_id):
        if model_id and model_id in available_ids and model_id not in candidates:
            candidates.append(model_id)

    add(requested_model)
    add("openrouter/auto")
    add("openrouter/free")
    add("qwen/qwen3-coder:free")
    add("google/gemma-4-31b-it:free")
    add("google/gemma-4-26b-a4b-it:free")
    add("nvidia/nemotron-3-super-120b-a12b:free")
    add("minimax/minimax-m2.5:free")

    for model_id in available_ids:
        if model_id.endswith(":free"):
            add(model_id)

    for model_id in available_ids:
        add(model_id)

    return candidates


def try_chat_with_fallbacks(api_key, candidate_models, messages):
    errors = []

    for index, model_id in enumerate(candidate_models):
        try:
            response = send_chat(
                api_key=api_key,
                model_id=model_id,
                messages=messages,
            )
            return model_id, response
        except requests.HTTPError as exc:
            error_text = str(exc)
            errors.append((model_id, error_text))

            if "429 Client Error" in error_text:
                time.sleep(1)

            if index == len(candidate_models) - 1:
                break

    summary = "\n".join(f" - {model}: {error}" for model, error in errors[-5:])
    raise RuntimeError(
        "所有候选模型都调用失败。最近几次错误如下：\n"
        f"{summary}\n"
        "如果包含 'Key limit exceeded'，说明你的 OpenRouter key 总额度已用尽，需要去后台重置或更换 key。"
    )


def main():
    load_env_file()
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise EnvironmentError("请先在环境变量中设置 OPENROUTER_API_KEY")

    requested_model = os.getenv("OPENROUTER_MODEL_ID", "openrouter/auto")

    models = list_models(api_key)
    available_ids = [model["id"] for model in models if "id" in model]

    if not available_ids:
        raise RuntimeError("当前没有可用模型，请检查 OpenRouter 账号和区域权限。")

    model_id = pick_model(requested_model, available_ids)
    if model_id != requested_model:
        print(f"警告：模型 {requested_model} 当前不可用或不适合作为默认值。")
        print(f"改为使用模型：{model_id}")

    messages = [{"role": "user", "content": "你好!"}]
    candidate_models = build_candidate_models(model_id, available_ids)
    used_model, response = try_chat_with_fallbacks(
        api_key=api_key,
        candidate_models=candidate_models,
        messages=messages,
    )

    print(f"最终使用模型：{used_model}")
    print("模型返回：")
    print(response["choices"][0]["message"]["content"])


if __name__ == "__main__":
    main()
