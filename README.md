# CPAMP v2 Panel Lite 镜像

为 [CLIProxyAPI](https://github.com/router-for-me/CLIProxyAPI) 的面板自动更新提供 [CPAMP](https://github.com/cpamp-hq/cpamp) v2 单文件面板。本仓库仅同步上游发布的 `management.html`，无需部署 CPAMP Manager Server。

**镜像会跟踪 Beta 预发布版。** [Latest](https://github.com/AkkunYo/cpamp-v2-panel/releases/latest) 用于 CPA 自动发现版本，版本号和发布说明保留上游的 Beta 标识。使用前请确认你信任上游及本镜像，面板会接触 CPA 管理凭据。

## 接入 CPA

在现有 `remote-management` 配置下修改这两个字段，保留其他配置。

```yaml
remote-management:
  panel-github-repository: "https://github.com/AkkunYo/cpamp-v2-panel"
  disable-auto-update-panel: false
```

等 CPA 完成更新后，刷新 `/management.html`。如需切回官方面板，将仓库地址改回 `https://github.com/router-for-me/Cli-Proxy-API-Management-Center` 并保持自动更新开启。

## 同步与验证

[GitHub Actions](https://github.com/AkkunYo/cpamp-v2-panel/actions/workflows/sync.yml) 每天北京时间 04:23 检查一次，也支持在 `main` 上手动运行。

- 在上游最近 100 条发布记录中，按版本号选择最新的 `v2.x.y-beta.N` 或 `v2.x.y`，跳过草稿。
- 发布前核对 GitHub 提供的文件大小和 SHA-256，再用上游 `checksums.txt` 核对面板摘要。校验只能确认与上游发布的文件一致。
- 新版本通过校验后原样发布，保留原始版本号。同版本同摘要跳过，发现降级或同版本面板被替换时停止并报错。
- 本地使用已认证的 GitHub CLI 和 Python 3 运行 `python3 sync.py` 即可验证上游文件，默认不会发布。

## 许可

面板来自 [cpamp-hq/cpamp](https://github.com/cpamp-hq/cpamp)，版权归上游作者所有。详见 [MIT 许可证](LICENSE)。本仓库为非官方镜像。
