# danbo-sources 源配置托管

自用影视 App 的动态源配置。App 启动时拉取 `sources.json`，无需发版即可增删源、切换可用状态。

## App 拉取地址（已实测可用）

```
https://raw.githubusercontent.com/qiaojingyu941101-star/suibiankan-sources/main/sources.json
```

## 文件说明

| 文件 | 用途 |
|------|------|
| `sources.json` | 源配置主文件（App 拉取这个） |
| `probe_sources.py` | 全源存活检测脚本（本机跑） |
| `README.md` | 本说明 |

## 数据结构

```jsonc
{
  "schema_version": 1,
  "updated_at": "ISO8601 时间戳（App 用来判断是否有更新）",
  "vod": [ { "name": "源名", "url": "CMS 接口", "type": "maccms", "enabled": true, "priority": 1, "jx_url": "云解析前缀" } ],
  "shortplay": [ ... ],   // 短剧源
  "live": [ { "name": "频道", "url": "m3u8 主线路", "backup": "备用线路", "type": "m3u8", "enabled": true } ],
  "resolvers": [ ... ],   // 云解析接口
  "danmaku": [ ... ]      // 弹幕接口
}
```

## App 端接入（Flutter 示例逻辑）

```dart
// 1. 启动时拉取
final resp = await http.get(Uri.parse(
  'https://raw.githubusercontent.com/qiaojingyu941101-star/suibiankan-sources/main/sources.json'));
if (resp.statusCode == 200) {
  final cfg = jsonDecode(resp.body);
  // 2. 缓存到本地 + 记录 updated_at
  await prefs.setString('sources_cache', resp.body);
}
// 3. 使用时：取 enabled=true 且 priority 最小的源，失败自动降级到下一个
```

## 维护流程

1. **加源**：编辑 `sources.json` 加一条 → git commit & push → App 下次启动自动生效
2. **删源/停用**：把 `enabled` 改为 `false`（保留记录，方便恢复）
3. **检测存活**：本地跑 `python probe_sources.py`，看哪些源还活着
4. **回滚**：git log 找旧版本恢复

## 安全提示

- 本仓库源数据来自公开 CMS 采集接口，仅供个人学习研究
- 请勿公开大范围传播，控制分享范围
