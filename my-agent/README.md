# My Agent · 世界现代设计史知识蒸馏

**当前：第 1 步，知识元类型与字段适配。** 不读入本次任务的章节正文，不建新知识卡、不迁移旧卡、不建关系、不生成知识图谱。章节材料由你在第 3 步提供。既有设计史资料仅用于确立适用领域、定位方式和仓库兼容性。

- [离线查看器](知识元类型适配.html)：在 GitHub 下载原文件，再双击用浏览器打开。可查 15 类映射、八类内容字段、共用元数据，也可以试跑类型条件并下载规则结果。无账号、联网请求或第三方脚本。也可在同一页面运行第 4 步的批量边界审查。
- [规则配置](type-profile.json)：CLI 与 HTML 共用的唯一配置，字段名、写作层、边界、建议优先项与历史别名都可机读。
- [My Agent 工作指令](AGENTS.md)：告诉 Agent 应该做哪些判断、何时停手。
- [标准与作业对照](design-notes.md)：三份文件的分工、分类冲突、仓库对照及报告范围。

## 自动化怎么用

需要 Node.js，不安装依赖。运行路径以仓库根目录为例：

```sh
node my-agent/adapt.cjs work
node my-agent/adapt.cjs archive
node my-agent/adapt.cjs request.json
node --test my-agent/adapter.test.cjs
```

`request.json` 只写**判断与字段名**，不是知识元。最少输入 `reading_type`；也可以输入以下无史实的结构测试：

```json
{
  "reading_type": "work",
  "fields": ["material_medium", "medium", "creator", "coordinates"]
}
```

结果给出适用类型、内容说明、字段表和旧字段映射。两列同时指向 `medium` 会提示冲突；不会覆盖或合并字段值。未映射键保留在检查输出里，不自动删改原材料。CLI 也接受 `-` 从标准输入读取，或 `--profile` 输出完整配置。

可选输入：`role`（受控角色）、`identity`（`uncertain` / `same` / `distinct`）、`has_assertion`、`necessary_endpoint`、`changes_focus`（后三者是布尔值）。省略代表未判，不等于否定。无论结果如何，都只是类型／字段建议，非准入、入库或验证通过。HTML 使用同一适配逻辑。

## 第 4 步接口

[批量边界审查与发现](step-04.md)已就绪，等待第三步真实判断批次。输出是待核问题和候选，不会更改类型、入库或建关系。

## 维护

改规则先改 `type-profile.json`，改路由规则用 `adapter.js`。如需重新生成 HTML，在仓库根目录运行 `python my-agent/build-html.py`，再运行测试。不要手改生成页来绕过契约。

此目录是可运行的第一步工具与 Agent 指令，不是已部署的聊天服务或能自动读章节的流水线。

## 交互知识图谱

[打开图谱说明／下载 HTML](graph/README.md)。基于仓库中既有 37 章、149 张草稿的章节导航。不替代第 3 步的章节输入，也不是正式关系图谱验收。
