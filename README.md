# Feitian

这是一个循序渐进练习大模型调用与 Agent 能力的小项目。

## 文件说明

- `step0.py`
  最基础的 OpenRouter 调用示例。
- `step1.py`
  支持连续对话，用户可以在终端里持续输入，模型会保留当前会话上下文。
- `step3.py`
  一个简单的 Agent 循环。模型只能返回 `命令:` 或 `完成:`，如果返回命令，程序会执行并把结果继续喂给模型。
- `step4.py`
  在 Agent 基础上加入了新闻搜索 skill，会读取 `Agent.md` 和 `SKILL.md` 作为系统提示。
- `Agent.md`
  Agent 通用规则。
- `SKILL.md`
  当前的新闻搜索 skill 说明。

## 运行方式

先在项目目录下准备 `.env`：

```env
OPENROUTER_API_KEY=你的_openrouter_key
```

然后运行对应脚本，例如：

```bash
python step1.py
python step3.py
python step4.py
```

## 说明

- `.env` 已被 `.gitignore` 忽略，不会上传到 GitHub。
- 如果某个模型不可用，代码里会优先尝试可用的免费模型。
- `step3.py` 和 `step4.py` 会执行模型返回的命令，只适合学习和实验，使用时请注意安全。
