# CI 本地 cron 化静态回归（2026-12-25）

主机侧，未启用任何外部服务，未安装 crontab，未碰设备。
承接 [CI_SBOM_PREP_2026-12-25.md](CI_SBOM_PREP_2026-12-25.md) 推荐第一阶段。

## 产物

- `scripts/ci-local-cron.py`（SHA256 `a1beb948…b321`）：包装
  `run-static-checks.py` 的 cron 入口。特性：flock 防重叠（被占
  exit 75 跳过）、超时 exit 124（默认 1800 s）、检查器 rc 透传、
  解析 `SUMMARY` 行、日志落 `backups/ci-local-logs/run-<UTC>.log`
  并轮转保留 30 份、`latest.json` 原子更新（rc/耗时/summary）。
- `docs/ci/onyx-ci.crontab.example`（SHA256 `c955c53f…39d`）：
  每日 04:17 示例行，仅示例。本 VM 无 `crontab` 命令（实测
  command not found），故未安装；有 cron 的机器上手动
  `crontab -e` 贴入，或用 Muse 定时任务等价触发同一脚本。

## 验证（本线实跑）

- 合成自测 `--self-test` **6/6 PASS**：pass 摘要解析、fail rc
  透传、缺 SUMMARY 记 null、锁竞争 rc=75、超时 rc=124、日志轮转。
- 真实全量跑一次：rc=0，22.9 s，**pass=107 fail=0 skip=17**
  （total 124；较此前 105 多 2 项为并行线新增检查），
  `latest.json` 与日志一致。

## 边界

- 只证主机侧静态/合成不变量，不证启动/KMI/恢复；SKIP 不算 PASS。
- 无异地冗余、无 PR 门禁、无失败通知（通知通道待定版）；
  公开仓/GitHub Actions 仍待 CI 公开边界拍板。
- 日志在 `backups/` 下，不入研究包。
