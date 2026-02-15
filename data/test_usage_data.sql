-- Token 用量统计测试数据
-- 按照 docs/usage_stats_spec.md 规格构建

-- 插入测试用户 (已有)
-- INSERT INTO users (id, username, phone, role) VALUES (1, 'testuser', '13800138000', 'user');

-- 插入 API Keys (已有)
-- INSERT INTO api_keys (id, user_id, key_hash, key_prefix, name, is_active, monthly_limit, monthly_usage) 
-- VALUES (1, 1, 'hash1', 'sk-test-key1', 'test-key-1', 1, 100.00, 0);

-- 插入 Providers (已有)
-- INSERT INTO providers (id, user_id, name, display_name, provider_type, is_enabled)
-- VALUES (1, 1, 'ollama', 'Ollama', 'ollama', 1);

-- 用量日志测试数据
-- 用户1 (testuser) 的用量数据
INSERT INTO usage_logs (api_key_id, user_id, provider_id, model_id, prompt_tokens, completion_tokens, total_tokens, latency_ms, cost, status, created_at) VALUES 
(1, 1, 1, 'llama2', 100, 200, 300, 1500, 0.003, 'success', '2026-02-01 10:00:00'),
(1, 1, 1, 'llama2', 150, 250, 400, 1200, 0.004, 'success', '2026-02-01 11:00:00'),
(1, 1, 1, 'llama2', 200, 300, 500, 1800, 0.005, 'success', '2026-02-02 09:00:00'),
(1, 1, 1, 'llama2', 120, 180, 300, 1100, 0.003, 'success', '2026-02-02 14:00:00'),
(1, 1, 1, 'llama2', 180, 220, 400, 1300, 0.004, 'success', '2026-02-03 10:30:00'),
(1, 1, 1, 'llama2', 100, 150, 250, 1000, 0.0025, 'success', '2026-02-03 15:00:00'),
(1, 1, 1, 'llama2', 200, 280, 480, 1600, 0.0048, 'success', '2026-02-04 08:00:00'),
(1, 1, 1, 'llama2', 150, 200, 350, 1250, 0.0035, 'success', '2026-02-05 12:00:00'),
(1, 1, 1, 'llama2', 100, 180, 280, 1100, 0.0028, 'success', '2026-02-10 09:00:00'),
(1, 1, 1, 'llama2', 180, 250, 430, 1400, 0.0043, 'success', '2026-02-12 10:00:00'),
(1, 1, 1, 'llama2', 200, 300, 500, 1700, 0.005, 'success', '2026-02-14 11:00:00'),
(1, 1, 1, 'llama2', 150, 220, 370, 1300, 0.0037, 'success', '2026-02-15 08:00:00');

-- 用户3 的用量数据 (不同用户)
INSERT INTO usage_logs (api_key_id, user_id, provider_id, model_id, prompt_tokens, completion_tokens, total_tokens, latency_ms, cost, status, created_at) VALUES 
(2, 3, 1, 'llama2', 300, 400, 700, 2000, 0.007, 'success', '2026-02-01 12:00:00'),
(2, 3, 1, 'llama2', 250, 350, 600, 1800, 0.006, 'success', '2026-02-03 14:00:00'),
(2, 3, 1, 'llama2', 400, 500, 900, 2500, 0.009, 'success', '2026-02-05 16:00:00'),
(2, 3, 1, 'llama2', 350, 450, 800, 2200, 0.008, 'success', '2026-02-10 10:00:00'),
(2, 3, 1, 'llama2', 280, 380, 660, 1900, 0.0066, 'success', '2026-02-14 15:00:00');

-- 用户5 (weixy) 的用量数据 - 使用 OpenAI
INSERT INTO usage_logs (api_key_id, user_id, provider_id, model_id, prompt_tokens, completion_tokens, total_tokens, latency_ms, cost, status, created_at) VALUES 
(3, 5, 2, 'gpt-4', 1000, 500, 1500, 3000, 0.03, 'success', '2026-02-01 09:00:00'),
(3, 5, 2, 'gpt-4', 1200, 600, 1800, 3500, 0.036, 'success', '2026-02-02 10:00:00'),
(3, 5, 2, 'gpt-4', 800, 400, 1200, 2500, 0.024, 'success', '2026-02-03 11:00:00'),
(3, 5, 2, 'gpt-3.5-turbo', 100, 50, 150, 500, 0.0005, 'success', '2026-02-03 14:00:00'),
(3, 5, 2, 'gpt-4', 1500, 800, 2300, 4000, 0.046, 'success', '2026-02-04 09:00:00'),
(3, 5, 2, 'gpt-3.5-turbo', 150, 80, 230, 600, 0.0008, 'success', '2026-02-04 15:00:00'),
(3, 5, 2, 'gpt-4', 1100, 550, 1650, 3200, 0.033, 'success', '2026-02-05 10:00:00'),
(3, 5, 2, 'gpt-4', 1300, 700, 2000, 3800, 0.04, 'success', '2026-02-10 09:00:00'),
(3, 5, 2, 'gpt-3.5-turbo', 200, 100, 300, 700, 0.001, 'success', '2026-02-10 14:00:00'),
(3, 5, 2, 'gpt-4', 1000, 500, 1500, 3000, 0.03, 'success', '2026-02-12 10:00:00'),
(3, 5, 2, 'gpt-4', 1400, 750, 2150, 3900, 0.043, 'success', '2026-02-14 11:00:00'),
(3, 5, 2, 'gpt-3.5-turbo', 180, 90, 270, 650, 0.0009, 'success', '2026-02-14 16:00:00'),
(3, 5, 2, 'gpt-4', 1200, 600, 1800, 3400, 0.036, 'success', '2026-02-15 09:00:00');

-- 一些错误请求
INSERT INTO usage_logs (api_key_id, user_id, provider_id, model_id, prompt_tokens, completion_tokens, total_tokens, latency_ms, cost, status, error_message, created_at) VALUES 
(1, 1, 1, 'llama2', 100, 0, 0, 500, 0, 'error', 'Connection timeout', '2026-02-05 18:00:00'),
(3, 5, 2, 'gpt-4', 0, 0, 0, 1000, 0, 'error', 'Rate limit exceeded', '2026-02-11 12:00:00');

-- 更新 API Key 的 monthly_usage
UPDATE api_keys SET monthly_usage = 0.0478 WHERE id = 1;
UPDATE api_keys SET monthly_usage = 0.0366 WHERE id = 2;
UPDATE api_keys SET monthly_usage = 0.4232 WHERE id = 3;
