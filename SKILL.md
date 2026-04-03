---
name: code-review
description: 代码合理性审查工具。基于本地 Git 仓库差异分析代码质量，检测重复代码、反模式、性能问题和最佳实践违背。触发词：代码审查、review 代码、检查这次提交、审查 diff、代码质量检查、最近一次提交。支持 Vue/TypeScript/JavaScript 项目。
---

# 代码审查 Skill

对本地 Git 仓库提交的新增代码进行合理性审查，输出结构化报告。

## 工作流程

### 1. 确定项目路径和分支

首先询问用户：
- **项目路径**: 本地仓库的完整路径（如 `D:\projects\admin`）
- **分支名**: 要审查的分支（默认为当前分支）
- **审查范围**: 
  - 最近一次提交
  - 暂存区变更
  - 工作区变更
  - 指定提交 hash
  - 两个分支/提交之间的差异

### 2. 使用 get_diff.py 获取代码差异

脚本位于: `C:\Users\a\Desktop\code-review-skill\skills\code-review\scripts\get_diff.py`

```bash
# 最近一次提交
python get_diff.py --json

# 暂存区
python get_diff.py --cached --json

# 工作区
python get_diff.py --working --json

# 特定提交
python get_diff.py <commit_hash> --json

# 两个分支/提交之间
python get_diff.py main feature-branch --json
```

**注意**: 需要先 `cd` 到目标项目目录再执行，或者修改脚本支持 `--cwd` 参数。

### 3. 读取审查规则

审查规则位于: `C:\Users\a\Desktop\code-review-skill\skills\code-review\references\rules.md`

在审查前读取此文件获取详细的检测模式。

### 4. 分析代码并输出报告

按以下维度审查：

#### Vue 特有问题

| 问题类型 | 检测点 | 严重程度 |
|---------|--------|---------|
| 重复模板 | 相同结构的 vnode 重复出现，应使用 v-for | 🔴 高 |
| 不必要的响应式 | 未在模板使用的 ref/reactive | 🟡 中 |
| 缺少 key | v-for 未绑定唯一 key | 🔴 高 |
| 直接修改 props | 对 props 进行赋值操作 | 🔴 高 |
| 过大组件 | 单文件超过 300 行 | 🟡 中 |
| 缺少类型 | Props/Emits 未定义类型 | 🟢 低 |
| 生命周期滥用 | 应使用 watch/computed 的地方用了 onMounted | 🟡 中 |

#### TypeScript/JavaScript 问题

| 问题类型 | 检测点 | 严重程度 |
|---------|--------|---------|
| any 类型滥用 | 显式 any 或隐式 any | 🟡 中 |
| 重复逻辑 | 相似代码块出现 2 次以上 | 🔴 高 |
| 魔法数字 | 硬编码数字无注释 | 🟢 低 |
| 过长函数 | 函数超过 50 行 | 🟡 中 |
| 深层嵌套 | 超过 3 层 if/for 嵌套 | 🟡 中 |
| 未处理错误 | catch 块为空或只 console.log | 🔴 高 |
| 内存泄漏 | 未清理的定时器/事件监听 | 🔴 高 |
| 不安全操作 | 可能为 null/undefined 时直接访问属性 | 🔴 高 |

#### 性能问题

| 问题类型 | 检测点 | 严重程度 |
|---------|--------|---------|
| 循环内请求 | for/forEach 内调用 API | 🔴 高 |
| 缺少防抖节流 | 高频事件无 debounce/throttle | 🟡 中 |
| 大列表渲染 | 未使用虚拟滚动 | 🟡 中 |
| 重复计算 | 应缓存但每次重新计算的值 | 🟡 中 |

### 5. 输出报告格式

```markdown
# 代码审查报告

**审查范围**: <commit-hash> (<commit-message>)
**项目**: <项目路径>
**分支**: <分支名>
**文件数量**: N 个
**发现问题**: 🔴 N 个 | 🟡 N 个 | 🟢 N 个

---

## 🔴 严重问题 (必须修复)

### 1. [问题标题]
- **文件**: `path/to/file.vue:行号`
- **问题**: 描述具体问题
- **建议**: 如何修复
- **代码示例**:
  ```vue
  // 修复后的代码示例
  ```

---

## 🟡 中等问题 (建议修复)

### 1. [问题标题]
- **文件**: `path/to/file.vue:行号`
- **问题**: 描述具体问题
- **建议**: 如何修复
- **当前代码**:
  ```javascript
  // 问题代码块
  ```
- **修复建议**:
  ```javascript
  // 修复后的代码块
  ```

---

## 🟢 轻微问题 (可选优化)

### 1. [问题标题]
- **文件**: `path/to/file.vue:行号`
- **问题**: 描述具体问题
- **建议**: 如何优化

---

## ✅ 做得好的地方

- 列出代码中值得肯定的实践

---

## 总结

整体评价和改进建议。
```

## 使用示例

```
用户: 审查 D:\projects\admin 的最近一次提交
AI: [切换到目录，执行 get_diff.py，分析 diff，输出报告]

用户: 审查 D:\projects\myapp 的 dev 分支和 main 分支差异
AI: [执行 get_diff.py main dev，分析差异，输出报告]

用户: 审查暂存区
AI: [执行 get_diff.py --cached，分析暂存区变更，输出报告]
```

## 注意事项

1. **必须指定项目路径**: 每次审查都需要用户指定或确认本地项目路径
2. **审查报告不保存**: 报告只在当前会话中输出，不保存到文件系统
3. **每个问题必须包含代码块**: 每个问题都要给出当前代码和修复建议
4. **文件级问题描述**: 如果是整个文件的问题，描述清楚文件名和具体位置
