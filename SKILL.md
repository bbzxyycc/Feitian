如果需要搜索新闻，使用如下命令，XXX 为用户希望搜索的关键词：

命令: curl -L -A "Mozilla/5.0" "https://news.google.com/rss/search?q=XXX&hl=zh-CN&gl=CN&ceid=CN:zh-Hans"

要求：
- 将 XXX 替换成合适的搜索关键词，必要时做 URL 编码。
- 当拿到 RSS 结果后，先阅读标题、来源、发布时间和摘要，再整理成中文回复。
- 如果用户问“最新新闻”“今天新闻”“最近新闻”，优先关注时间较新的条目。
- 如果 RSS 没有结果或内容不相关，再决定是否继续给出另一条搜索命令。
