# 工作循环

AI协作交付系统围绕 install、sync、update、resolve、uninstall、verify 形成闭环。每个动作都应可追溯、可验证、可回滚。

## 生命周期

- `install`：扫描目标项目，写入入口包和治理文件；已有业务文件不覆盖。
- `sync`：把已安装的 managed files 同步到当前装载包；用户改过的文件进入冲突队列。
- `update`：先检查 compat，再执行同步。
- `resolve`：显式解决冲突，更新安装态 manifest hash。
- `uninstall`：删除 manifest 管理的文件，保留业务文件和需归档证据。
- `verify`：检查 manifest hash、源码编译、安装生命周期和负例阻断。

## 执行顺序

先读正本，再判断影响面；先做最小改动，再跑最小验证；最后记录验证结果和剩余风险。
