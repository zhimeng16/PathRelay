# 验证与 smoke

验证证明当前仓的装载器、装载包和兼容路径仍然可运行。

## 默认验证

```bash
bash scripts/verify.sh
```

该脚本检查关键文件存在、装载器语法、current manifest、legacy manifest、入口结构、安装指针，并调用 smoke。

## smoke

```bash
bash tests/run_smoke.sh
```

smoke 在临时目录创建示例项目，覆盖 legacy install、重复 install、回滚断言、legacy 到 current、冲突 resolve、update compat、entry structure、tamper block、missing hash block、identity mismatch、boundary block、负例包阻断和 uninstall 后业务验证。

验证结束后会写入 `records/verification/smoke-latest.json`。
