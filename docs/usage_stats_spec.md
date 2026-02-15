# Token 用量统计模块设计

## 1. 数据模型

### 1.1 UsageLog (用量日志)
表名: `usage_logs`

| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| api_key_id | Integer | 外键，关联 API Key |
| user_id | Integer | 外键，关联用户 |
| provider_id | Integer | 外键，关联 Provider |
| model_id | String(50) | 模型ID |
| prompt_tokens | Integer | 提示词 token 数 |
| completion_tokens | Integer | 补全 token 数 |
| total_tokens | Integer | 总 token 数 |
| latency_ms | Integer | 请求延迟(毫秒) |
| cost | Decimal(12,6) | 成本(美元) |
| status | String(20) | 状态: success/error |
| error_message | Text | 错误信息 |
| request_data | Text | 请求数据(JSON) |
| response_data | Text | 响应数据(JSON) |
| created_at | DateTime | 创建时间 |

### 1.2 APIKey 用量汇总
表名: `api_keys` 已有字段

| 字段 | 类型 | 说明 |
|------|------|------|
| monthly_limit | Numeric(12,2) | 月限额(美元) |
| monthly_usage | Numeric(12,2) | 月用量(美元) |

---

## 2. API 接口

### 2.1 用量日志查询
```
GET /api/usage/logs
Query: limit, offset, user_id, api_key_id, provider_id, model_id, start_date, end_date
```

### 2.2 用量汇总
```
GET /api/usage/summary
Query: user_id, api_key_id, start_date, end_date
```

### 2.3 Token 用量统计(新增)
```
GET /api/usage/tokens
Query: user_id, api_key_id, group_by(day/model/provider), start_date, end_date
```

### 2.4 用户 Token 统计(新增)
```
GET /api/usage/user/{user_id}
Query: start_date, end_date
```

### 2.5 API Key Token 统计(新增)
```
GET /api/usage/apikey/{api_key_id}
Query: start_date, end_date
```

---

## 3. 响应格式

### 3.1 Token 用量统计响应
```json
{
  "period": "2024-01",
  "total_tokens": 1000000,
  "total_cost": 10.50,
  "by_day": [
    {
      "date": "2024-01-01",
      "prompt_tokens": 50000,
      "completion_tokens": 30000,
      "total_tokens": 80000,
      "cost": 0.85
    }
  ],
  "by_model": {
    "gpt-4": {
      "prompt_tokens": 40000,
      "completion_tokens": 20000,
      "total_tokens": 60000,
      "cost": 0.60
    }
  }
}
```

---

## 4. 后台定时任务

### 4.1 任务配置
- 任务名称: `sync_usage_stats`
- 执行间隔: 每小时执行一次
- 功能:
  1. 从各 Provider 获取实时用量
  2. 更新 API Key 的 monthly_usage
  3. 清理过期日志(保留90天)

### 4.2 任务实现
使用 APScheduler 或 FastAPI BackgroundTasks 实现

---

## 5. 前端展示

### 5.1 用量统计页面
- 总 Token 用量(本月)
- 总成本(本月)
- 按模型分布(饼图)
- 按日期趋势(折线图)
- 最近请求日志(表格)

### 5.2 筛选条件
- 时间范围: 今天/本周/本月/自定义
- API Key 选择
- Provider 选择
