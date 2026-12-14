# 业务需求探索（business-requirements-discovery）

通过业务对话澄清软件需求，帮助使用者讲清工作中的问题、期望和规则，形成可确认的需求文档、可追溯的业务知识模型及价值取舍。适用于新系统设想，也适用于已有功能改动。

## 适合什么任务

- 从一句话想法开始，逐步核对参与者、工作场景、核心流程和例外。
- 整理用户故事、业务规则、计算口径与可观察的验收例。
- 区分当前做法、已确认目标、建议和待定事项。
- 结合证据讨论现在做、缩小范围、先验证或暂缓。
- 持续维护需求成果、业务模型和知识图谱。

单纯润色文档、编写代码或评审技术架构不属于本技能的主要范围。需求确认和价值认可不等于实施授权，也不代表已批准排期、发布或通知他人。

## 如何使用

将整个 `business-requirements-discovery` 目录放入所用 AI 工具支持的 Skill 目录，保留子目录结构；具体加载方式以宿主工具为准。执行入口为 [SKILL.md](SKILL.md)。

可以提供业务想法、已有需求、实际操作案例或相关资料，无需先填写完整模板。例如：

```text
使用 business-requirements-discovery 帮我梳理需求。
我们现在用表格登记客户跟进，经常遗漏下次联系时间，
希望改善这件事。请从实际工作场景开始问，并一起判断是否值得做系统。
```

继续已有项目时，提供现有成果和本次变化：

```text
使用 business-requirements-discovery 更新已有需求。
请先读取当前需求文档和业务知识模型，再核对新增的退款场景，
更新受影响的规则、验收例和图谱，保留未受影响的结论。
```

对话使用业务语言，优先讨论具体工作和结果。未知的企业规则保持待定，不用通用惯例替代事实；需要判断和确认的内容会向用户回放。

## 交付内容

| 成果 | 用途 |
| --- | --- |
| `需求文档.md` | 面向业务读者说明问题、价值、范围、故事、规则、验收和取舍 |
| `业务知识模型.json` | 保存结构化业务模型及来源、关系和确认状态 |
| `业务知识模型说明.md` | 供专业读者审阅概念、规则、行为、状态和追溯 |
| `知识图谱.html` | 离线查看业务联系，支持搜索、筛选和详情阅读 |

默认在工作区的 `需求探索/<业务主题>/` 中保存成果，也可指定其他位置。只探索部分范围或信息尚不充分时，交付会注明覆盖范围和待定项。

## 模型工具

随包工具要求 Python 3.10+，仅使用标准库。以下命令从本技能根目录运行，将 `path/to/output` 替换为实际成果目录：

```shell
python scripts/model_tools.py validate path/to/output/业务知识模型.json
python scripts/model_tools.py build path/to/output/业务知识模型.json --out path/to/output
```

模型格式见 [业务知识模型契约](references/model.md)。`validate` 检查结构并报告错误和完整性提醒；`build` 校验后生成模型说明与知识图谱，保留输入模型。退出码 `0` 表示成功，`2` 表示校验或处理失败。

输出文件已存在时默认拒绝覆盖；确认文件属于当前任务且可更新后，可为 `build` 增加 `--overwrite`。需求文档由助手根据访谈与证据撰写，工具不会自动生成或更新需求文档。

结构校验通过不代表业务含义正确。生成后仍需核对各成果的一致性，并在浏览器中检查图谱的中文、搜索、筛选和关系详情。

## 文件导航

| 文件或目录 | 内容 |
| --- | --- |
| [SKILL.md](SKILL.md) | 对话约定、探索循环、交付与授权边界 |
| [agents/openai.yaml](agents/openai.yaml) | 宿主界面使用的名称和简介 |
| [references/discovery.md](references/discovery.md) | 场景探索、追问与冲突处理 |
| [references/value.md](references/value.md) | 需求价值与投入取舍 |
| [references/model.md](references/model.md) | 业务知识模型格式与建模要求 |
| [references/deliverables.md](references/deliverables.md) | 需求文档与成果交付规则 |
| [scripts/model_tools.py](scripts/model_tools.py) | 模型校验、说明和图谱生成工具 |
| [assets/graph.html](assets/graph.html) | 图谱生成使用的离线 HTML 模板 |

运行和分享时应保留完整目录，尤其是 `scripts/` 与 `assets/` 的相对位置。
