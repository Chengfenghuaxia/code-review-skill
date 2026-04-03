# 代码审查规则参考

详细的审查规则和检测模式。

## Vue 规则

### V-001: 重复模板结构

**检测模式**: 相同的 HTML 结构重复 3 次以上

```vue
<!-- 问题代码 -->
<div class="card">
  <div class="card-header">用户A</div>
  <div class="card-body">...</div>
</div>
<div class="card">
  <div class="card-header">用户B</div>
  <div class="card-body">...</div>
</div>
<div class="card">
  <div class="card-header">用户C</div>
  <div class="card-body">...</div>
</div>

<!-- 修复方案 -->
<div v-for="user in users" :key="user.id" class="card">
  <div class="card-header">{{ user.name }}</div>
  <div class="card-body">...</div>
</div>
```

### V-002: 缺少 v-for key

**检测模式**: `v-for` 没有 `:key` 或使用 index 作为 key

```vue
<!-- 问题代码 -->
<div v-for="(item, index) in items" :key="index">

<!-- 修复方案 -->
<div v-for="item in items" :key="item.id">
```

### V-003: 直接修改 props

**检测模式**: 对 `props.xxx =` 赋值操作

```vue
<!-- 问题代码 -->
props.data = newData

<!-- 修复方案 -->
emit('update:data', newData)
```

### V-004: 不必要的响应式

**检测模式**: `ref()` 或 `reactive()` 定义的变量未在 template 使用

```typescript
// 问题代码
const tempData = ref([]) // 仅用于计算，不需要响应式

// 修复方案
const tempData = [] // 普通变量
```

### V-005: watch 滥用

**检测模式**: watch 中进行简单的数据转换

```typescript
// 问题代码
watch(() => props.count, (val) => {
  doubleCount.value = val * 2
})

// 修复方案
const doubleCount = computed(() => props.count * 2)
```

### V-006: 过大组件

**检测模式**: 单文件超过 300 行

建议拆分为：
- 子组件
- Composables
- 工具函数

## TypeScript 规则

### T-001: any 类型滥用

**检测模式**: 显式 `any` 或隐式 any（无类型注解的参数）

```typescript
// 问题代码
function process(data: any) { ... }
const result = data.map(x => x.value) // data 类型未知

// 修复方案
interface DataType {
  value: number
}
function process(data: DataType[]) { ... }
```

### T-002: 非空断言滥用

**检测模式**: 过多的 `!` 非空断言

```typescript
// 问题代码
const value = data!.items!.first()!

// 修复方案
const value = data?.items?.first() ?? defaultValue
```

### T-003: 类型断言滥用

**检测模式**: 过多的 `as` 类型断言

```typescript
// 问题代码
const el = event.target as HTMLInputElement
const data = response as ApiResponse

// 修复方案：使用类型守卫
function isInputElement(el: EventTarget | null): el is HTMLInputElement {
  return el instanceof HTMLInputElement
}
```

## JavaScript 逻辑规则

### J-001: 重复代码块

**检测模式**: 相似度 > 70% 的代码块出现 2 次以上

```typescript
// 问题代码
function formatUserName(user) {
  if (user.firstName && user.lastName) {
    return `${user.firstName} ${user.lastName}`
  }
  return user.email
}

function formatAdminName(admin) {
  if (admin.firstName && admin.lastName) {
    return `${admin.firstName} ${admin.lastName}`
  }
  return admin.email
}

// 修复方案
function formatName(person: { firstName?: string; lastName?: string; email: string }) {
  if (person.firstName && person.lastName) {
    return `${person.firstName} ${person.lastName}`
  }
  return person.email
}
```

### J-002: 魔法数字

**检测模式**: 硬编码的数字无注释

```typescript
// 问题代码
setTimeout(callback, 3000)
if (status === 200) { ... }

// 修复方案
const DEBOUNCE_DELAY = 3000 // 3秒防抖延迟
const HTTP_OK = 200
setTimeout(callback, DEBOUNCE_DELAY)
```

### J-003: 过长函数

**检测模式**: 函数超过 50 行

建议：
- 提取子函数
- 使用早返回减少嵌套
- 单一职责原则

### J-004: 深层嵌套

**检测模式**: 超过 3 层嵌套

```typescript
// 问题代码
if (a) {
  if (b) {
    if (c) {
      if (d) {
        // ...
      }
    }
  }
}

// 修复方案：早返回
if (!a) return
if (!b) return
if (!c) return
if (!d) return
// ...
```

### J-005: 空错误处理

**检测模式**: `catch` 块为空或只有 `console.log`

```typescript
// 问题代码
try {
  await api.fetch()
} catch (e) {
  console.log(e)
}

// 修复方案
try {
  await api.fetch()
} catch (e) {
  logger.error('API fetch failed', { error: e, context: {...} })
  notifyUser('操作失败，请重试')
}
```

### J-006: 循环内请求

**检测模式**: `for`/`forEach` 内调用异步 API

```typescript
// 问题代码
for (const id of ids) {
  await api.getDetail(id)
}

// 修复方案：并行请求
await Promise.all(ids.map(id => api.getDetail(id)))
// 或使用并发控制
await Promise.all(ids.map(id => limit(() => api.getDetail(id))))
```

## 性能规则

### P-001: 缺少防抖节流

**检测模式**: 高频事件（input/scroll/resize）无 debounce/throttle

```typescript
// 问题代码
input.addEventListener('input', handleInput)

// 修复方案
input.addEventListener('input', debounce(handleInput, 300))
```

### P-002: 重复计算

**检测模式**: 循环内重复计算相同值

```typescript
// 问题代码
items.map(item => expensiveCalculation(props.baseValue) + item.value)

// 修复方案
const base = expensiveCalculation(props.baseValue)
items.map(item => base + item.value)
```

### P-003: 内存泄漏风险

**检测模式**: 未清理的 `setInterval`/`setTimeout`/事件监听

```typescript
// 问题代码
onMounted(() => {
  setInterval(() => { ... }, 1000)
  window.addEventListener('resize', handleResize)
})

// 修复方案
onMounted(() => {
  const timer = setInterval(() => { ... }, 1000)
  window.addEventListener('resize', handleResize)

  onUnmounted(() => {
    clearInterval(timer)
    window.removeEventListener('resize', handleResize)
  })
})
```

## 安全规则

### S-001: XSS 风险

**检测模式**: `v-html` 使用用户输入

```vue
<!-- 危险代码 -->
<div v-html="userContent"></div>

<!-- 修复方案 -->
<div>{{ userContent }}</div>
<!-- 或使用 DOMPurify -->
<div v-html="sanitize(userContent)"></div>
```

### S-002: 敏感信息暴露

**检测模式**: 代码中包含 API key/密码/密钥

```typescript
// 危险代码
const API_KEY = 'sk-xxxxx'

// 修复方案
const API_KEY = process.env.API_KEY
```

## 命名规范

### N-001: 有意义的命名

| 问题 | 建议 |
|-----|------|
| `data`, `info`, `temp` | 具体描述：`userData`, `errorInfo`, `cachedResult` |
| `flag`, `check` | 布尔语义：`isValid`, `hasPermission`, `shouldRender` |
| `arr`, `list` | 复数形式：`users`, `items` |
| `obj` | 描述内容：`config`, `options`, `params` |

### N-002: 函数命名约定

| 类型 | 前缀 | 示例 |
|-----|------|------|
| 获取数据 | get/fetch | `getUserInfo`, `fetchList` |
| 设置数据 | set/update | `setTheme`, `updateProfile` |
| 布尔判断 | is/has/can | `isValid`, `hasPermission` |
| 事件处理 | handle/on | `handleSubmit`, `onClick` |
| 转换数据 | to/format | `toString`, `formatDate` |
