# 门禁分级

G 分级描述交付前必须满足的证据门。门禁不是形式检查，而是防止“看起来完成但无法复现”。

## G0：正本存在

规格、任务、目标或发布正本必须存在。没有正本时，先补正本或报告缺口。

## G1：验证通过

能运行验证就运行。当前仓的默认入口是 `bash scripts/verify.sh`，smoke 入口是 `bash tests/run_smoke.sh`。

## G2：契约不破坏

schema、manifest、compat、hash、负例夹具必须保持一致。改 package `files/` 后，manifest hash mismatch 必须为 0。

## G3：风险已记录

无法验证、刻意保留或需要人工复核的内容，必须写入报告。
