# 业务知识模型：Agent 执行契约

模型保存可审阅的业务结论及依据，不保存内部推理。业务需求文档解释业务，JSON 是校验与派生视图的输入。每条信息设主要定义位置；跨文档允许为阅读需要做最少复现，保持语义一致。

## 文件结构

UTF-8 JSON 顶层字段全部提供：

| 字段 | 类型与内容 |
|---|---|
| `version` | 数字 `1` |
| `title` | 本业务主题的名称 |
| `phase` | `draft` 探索草稿、`ready` 已确认成果、`paused` 已暂存 |
| `sources` | 依据记录数组，每条含 `id`、`kind`、`label`、`locator`、`summary` |
| `items` | 知识条目数组，见下表 |
| `relations` | 关系数组，每条含 `from`、`to`、`kind`、`label`、`status`、`sources` |
| `value` | 价值讨论记录，见后文 |

所有 ID 用字母开头，后接字母、数字、下划线或连字符，全局唯一；名称变化保留 ID。依据的 `kind` 为 `user`、`document`、`code` 或 `observation`，其余字段为非空字符串。`locator` 给足可核实的位置，如材料章节或本次用户确认的主题；不复制私密对话或无关个人信息。`summary` 准确概括所支持的结论，不能编造来源。

条目的共同字段全部提供：

| 字段 | 含义 |
|---|---|
| `id`、`kind`、`name`、`statement` | 稳定 ID、条目类型、业务名称、一段业务定义或结论 |
| `status` | `confirmed` 已确认、`proposed` 建议、`open` 待确认 |
| `context` | `current` 现状、`target` 目标、`shared` 两者共同适用 |
| `scope` | `included` 本次涉及、`deferred` 暂缓、`excluded` 本次不做 |
| `sources` | 依据 ID 数组，已确认条目至少一个依据 |
| `details` | 按类型提供的说明对象，各值为非空字符串 |

`confirmed` 的语义：现状有可靠依据；涉及目标业务政策的结论已由用户明确确认。工具只能检查依据存在，Agent 负责核实其实际支持结论。部分条件未知时，将条目保持 `open` 或拆出已确认部分，不在已确认条目中混入未确认条件。

## 类型与深度

`details` 只使用对应类型所列字段。用自然语言、明确公式、Markdown 表格或有序步骤表达；内容须能独立理解。适用但未知的内容写“待确认：具体缺什么及影响”，并保持 `open`；确实不适用的字段写明原因，不用空串凑结构。

| `kind` | 含义 | `details` 字段及必须表达的语义 |
|---|---|---|
| `requirement` | 需求 | `problem` 受影响场景与困难；`benefit` 预期价值及条件；`boundary` 范围与限制 |
| `story` | 用户故事 | `who` 使用者；`situation` 工作场景；`goal` 希望完成的工作；`outcome` 预期改善；`exceptions` 重要例外 |
| `object` | 业务对象 | `attributes` 属性名称、含义、类型、必要性、约束与计量口径；`relationships` 方向、基数、可选性及引用后果；`states` 状态及进入/离开条件；`lifecycle` 新建、修改、作废、删除、归档与历史处理 |
| `behavior` | 行为 | `actor` 执行者；`preconditions` 前置条件；`inputs` 输入与来源；`results` 完成后对象及状态变化；`failures` 失败、重复、撤销及下游影响 |
| `rule` | 规则 | `level` 字段/对象内/跨对象或独立复用；`conditions` 精确判断及例外；`inputs` 输入来源、单位与时点；`applies_to` 适用范围及引用行为；`outcomes` 满足/不满足的判定结果与处理约定 |
| `process` | 流程与联动 | `trigger` 起点；`steps` 顺序、角色及对象变化；`branches` 条件与分支；`end` 结束条件；`exceptions` 驳回、撤回、失败、重试及终止 |
| `report` | 查询统计 | `purpose` 业务问题；`sources` 来源对象；`joins` 关联键、基数及重复统计处理；`calculation` 过滤、计算、时间范围、精度及例外；`output` 结果列、排序、汇总及必要导出 |
| `role` | 角色 | `responsibility` 职责；`permissions` 可查看/操作范围、数据范围与例外 |
| `scenario` | 验收场景 | `given` 初始条件；`when` 操作或事件；`then` 可观察结果；`category` 正常/边界/异常及说明 |

规则只表达判断，动作及其后果在行为中表达；区分对象自身变化、跨对象后果、流程启动和界面即时反馈。同步还是异步、失败是否回滚、补偿或人工处理取决于已确认业务要求，不预设架构。

图谱关系也须有业务含义，`label` 写能读懂的动词或短语。`status`、`sources` 的要求与条目相同。`kind` 和允许的起终点：

| 关系 | 起点 → 终点 |
|---|---|
| `supports` | story/object/behavior/rule/process/report/role → requirement |
| `verifies` | scenario → requirement |
| `affects` | behavior → object |
| `governed_by` | behavior/process → rule |
| `performed_by` | behavior → role |
| `uses` | report → object |
| `contains` | process → behavior |
| `depends_on` | requirement → requirement |
| `related_to` | 任意两个不同条目；解释具体关系，不用它代替前述类型 |

每个故事、行为、规则、流程及报表至少有一条 `supports`，每个验收场景有一条 `verifies`。每个本次涉及的需求至少有一个验收场景。实际参与的角色、对象、规则等通过相应类型连接；文本中的公式、基数与失败策略仍需语义核对，连线不能替代定义。

## 价值记录

`value` 全部字段提供：

- 字符串：`problem` 问题；`benefit` 预期改善；`costs` 投入及未知；`recommendation` Agent 建议；`reason` 用户决定理由或尚待判断的原因；`revisit` 复议/验证条件，明确无需复议时说明原因。
- 字符串数组：`basis` 依据 ID；`alternatives` 备选办法及影响；`unknowns` 尚未知晓的信息；`decision_sources` 用户决定的依据 ID。
- `decision`：`pending` 待决定、`do` 现在做、`reduce` 缩小范围、`validate` 先验证、`defer` 暂缓、`decline` 本次不做。
- `decision_status`：`open`、`proposed` 或 `confirmed`。标为已确认时，`decision` 不能待决定，且 `decision_sources` 至少包含一条用户依据。推荐获认可只说明已展示的取舍被接受，不授权开发或外部行动。

初次探索允许模型无条目；价值尚未讨论时使用明确的待定文字、`pending`、`open` 及空依据数组，不代填结论。模型成熟后补实际已讨论的信息。

`ready` 仅用于完成价值讨论、用户已作决定、所有本次涉及条目及涉及这些条目的关系均已确认，且本次需求有验收覆盖的成果。否则使用 `draft` 或用户要求暂存时的 `paused`，说明缺口。暂缓/不做也可有完整的已确认成果，实施范围仍据其决定表达。

## 更新与核对

业务事实以条目和其依据记录为主，需求文档按阅读任务表达，图谱和专业说明由模型生成。Agent 核对文档与模型的双向一致性；工具检查结构、唯一 ID、有效关系端点、依据引用、类型约束、需求覆盖及确认状态。

每个需求在 `需求文档.md` 设 `<a id="需求ID"></a>` 锚点，故事、规则、验收表就近用可读名称和必要的 ID 追溯。变更时更新受影响条目与关系，重新生成专业说明和图谱，核对文档锚点及变更范围。图谱内提供需求段落链接；浏览器无法直接展示 Markdown 时，通过交付平台打开相应文档。
