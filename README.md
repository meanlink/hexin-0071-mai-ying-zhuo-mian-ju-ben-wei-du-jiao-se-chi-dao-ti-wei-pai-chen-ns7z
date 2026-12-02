# 麦影 · 桌面剧本围读角色迟到替位排程

榆树街剧读班围读两段短剧，过去开场靠助教问谁还没到，替读常拿走已经在念旁白的人，主演迟到归位也缺一句共同确认的交接线。麦影保存匿名读者、角色及提示行，用合成到场和右删失资料辅助挑替位。围读现场只有一人持有一条角色台词，换回主演时保留同一提示行的换手回执。人名由匿名码替代。

```sh
cp .env.example .env
docker compose up -d --build --wait
curl -fsS http://127.0.0.1:18500/health
docker compose exec -T backend python -m scripts.seed_demo
```

网关、直连 API、数据库端口为 18500、19500、18000，契约在 `/openapi.json`。Nginx、FastAPI、worker、PostgreSQL、Redis 均探活。宿主端口、JWT、数据库密码和 seed 开关在 `.env`。

| 角色 | 默认演示密码 | 工作 |
|---|---|---|
| operator | `operator-hexin-demo` | 记录到场、候场和原角色接回 |
| admin | `admin-hexin-demo` | 核对概率与有效替位后启用台词 |
| viewer | `viewer-hexin-demo` | 看匿名台账、概率和提示行回执 |

## 练读剧本

1. 19:00，读桌 `TABLE-ASH` 先开旁白 `ROLE-NOTE`，读者为 `READ-BUSY-4`。
2. 19:10，灯台段的原读者未到，助教按余下 2 分钟开候场。
3. 模型对同一批到场样本只拟合一回，按 45% 门槛筛出需要替读的角色，再在整张读桌上统一排位：先让最多角色有人读，再比替读的历史相对风险总分，一人只领一角。旁白虽历史上很快，也会因正在读另一角被排除。
4. 管理员只能给当前排位指定的那位替读激活；重复提交同一位是幂等重试，换人会被拒。
5. 19:15，原读者 `READ-PRIM-7` 签到。签到、开新的候场或启用台词都会让未启用的排位失效并按现场重算；模型没算完时旧排位不能领词。
6. 提示行确认时，同事务关闭替读行、启用主演行并存续读回执。

Cox 比例风险模型对 162 个模拟候场记录拟合含 L2 惩罚的部分似然，使用 Breslow 处理同刻及基线累计风险。协变量为回执延迟、远程和排练次数。给出已等时刻到宽限截止的条件到场概率，低于 45% 时才建议可用候补，按历史相对风险排序。排位和读者占用分别检查。`/tables` 提供读桌与签到，`/watches` 提供候场、启用和续读；`GET /watches/{id}` 的 `plan_current`、`claimable`、`claimable_reader` 说明这份排位是否还能领词。六份 SQL 保存名册、校准、独占台词、换手回执和整桌排位。可安装 `backend/requirements.txt` 后运行 `uvicorn main:app` 和 `python -m core.queue_worker`。许可证见 `LICENSE`。
