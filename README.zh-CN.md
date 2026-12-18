# What Agents Forget

一个可复现的小型实验项目，研究 LLM Agent 在长任务中会记住什么、忘记什么，
以及错误如何累积。

[English](README.md)

长任务很少是一下子失败的。第一条消息里的约束在摘要里悄悄消失；旧价格和新价格
同时留在上下文里；记忆检索找到了相似但无关的内容。这个仓库把这些失败变得
可见、可测量、容易实验，代码保持小而可读。

## 快速开始

只需要 Python 3.10+，没有第三方依赖。

```bash
git clone https://github.com/codeyoungth/what-agents-forget
cd what-agents-forget
PYTHONPATH=src python3 -m context_drift evaluate
```

这会对 `tasks/tasks.json` 中的合成任务运行确定性基线评测，生成
`results/baseline.json` 和 `results/baseline.md`。

查看单个任务在不同策略下保留了什么：

```bash
PYTHONPATH=src python3 -m context_drift demo --task zh-en-support
```

运行测试：

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## 对比的四种上下文策略

- **full_history**：保留全部事件原文
- **rolling_summary**：把较早事件压缩成抽取式摘要，近期事件保留原文
- **structured_ledger**：用账本保存约束和当前事实，被取代的旧事实直接移除
- **retrieval_memory**：按与最终问题的词面相关性检索历史事件（小型 BM25）

任务是事件流：指令、工具结果、更新、干扰、失败和恢复。评分基于子串匹配——
如果事实或约束不在渲染出的上下文里，Agent 就用不了它。这样实验测的是
上下文层，而不是某个模型本身的智力。

## 基线结果

12 个合成任务上的确定性模拟。没有调用任何模型；这是上下文层基线，
不是模型排行榜。

| 策略 | 约束保留 | 旧事实残留 | 恢复 | 事实召回 | 平均上下文 token | 最终成功 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| full_history | 1.00 | 1.00 | 1.00 | 1.00 | 106 | 0.00 |
| rolling_summary | 0.83 | 0.67 | 1.00 | 0.60 | 73 | 0.08 |
| structured_ledger | 1.00 | 0.00 | 1.00 | 1.00 | 46 | 1.00 |
| retrieval_memory | 0.75 | 0.33 | 0.75 | 0.26 | 47 | 0.00 |

几点说明：

- 全历史从不遗忘——包括已经失效的事实。
- 滚动摘要会丢掉不显眼的约束，也会保留一部分旧事实。
- 账本在这里看起来完美，部分原因是任务数据带有结构化标注；从原始文本中
  可靠抽取结构正是实践中的难点，也是计划中的实验。
- 检索便宜，但对最终问题没提到的内容是盲的。

方法见 [docs/experiments/001-context-strategies.md](docs/experiments/001-context-strategies.md)，
具体失败案例见 [docs/failure-gallery.md](docs/failure-gallery.md)。

## 局限

- 任务是手写的合成数据，用于研究机制，不用于给模型排名。
- 子串评分测的是上下文可见性，不是推理质量。
- 账本策略受益于任务数据中的结构化标注，尚未建模真实抽取错误。
- token 数是粗略估计（词数 + 中文字符数）。

## 引用与许可证

引用方式见 [CITATION.cff](CITATION.cff)。MIT 许可证，见 [LICENSE](LICENSE)。
