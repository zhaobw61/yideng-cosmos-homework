# Yideng Cosmos 区块链作业

基于 [cosmos/example](https://github.com/cosmos/example) 开发的单验证者本地区块链及只读浏览器。上游起点 commit：`d253d9c4452f0352f9d2b10671f24820d6a068e2`。保留上游源码与 `chain/LICENSE`。本项目增加自定义创世配置、启动脚本与 HTML/JavaScript/Python 浏览器。

## 作业功能

| 要求 | 实现 |
|---|---|
| 区块链 | Cosmos SDK 链 `yideng-token-1` |
| Token | 原生 YD，1 YD = 1000000 uyd |
| 钱包与转账 | CLI 创建 Alice/Bob，签名及广播 bank 转账 |
| 矿工 | 采用 Cosmos 验证者机制，自质押 100 YD 并出块 |
| 浏览器 | 节点、区块、交易、余额、验证者查询 |
| RPC | 本机 28657 端口 |

这是本地教学链，钱包为命令行钱包，网页只读；未部署公共测试网。

## 环境与启动

macOS/Linux，Go（go.mod 要求 1.26.5，可自动下载工具链）、Python 3.10+、Git。首次构建需要联网与一定磁盘空间。

在仓库根目录：

```bash
./scripts/build.sh
./scripts/init.sh
./scripts/start.sh
```

保留节点终端，再开终端在仓库根目录运行：

```bash
python3 explorer/server.py
```

打开 <http://127.0.0.1:8080>。RPC 为 <http://127.0.0.1:28657/status>，P2P 28656，gRPC 9290，诊断接口 6260。所有接口仅供本机访问。

初始化分配 Alice 1000 YD、Bob 100 YD，Alice 自质押 100 YD。脚本不会覆盖已初始化目录；中断初始化会要求检查现场。停止服务用 Ctrl+C；重启只执行 start.sh，不要重新初始化。

## 钱包转账演示

在仓库根目录、节点运行时：

```bash
BOB_ADDR=$(./bin/yidengd keys show bob -a --home ./data/token-node --keyring-backend test)
./bin/yidengd tx bank send alice "$BOB_ADDR" 2500000uyd --chain-id yideng-token-1 --node tcp://127.0.0.1:28657 --home ./data/token-node --keyring-backend test --fees 0uyd
```

核对后输入 y。保存返回的交易哈希，等出块后查询：

```bash
./bin/yidengd query tx 你的交易哈希 --node tcp://127.0.0.1:28657 --home ./data/token-node
./bin/yidengd keys list --home ./data/token-node --keyring-backend test
python3 scripts/status.py
```

浏览器余额输入框使用 keys list 返回的新地址；交易输入框填本次哈希，区块输入框填交易结果中的高度。网页中的预填地址、70 块和交易哈希属于原作者的课堂演示，新初始化不会生成相同密钥、交易或区块位置，请替换后查询；Alice/Bob 快捷按钮同样指向原演示地址。

## 已完成的课堂验收

原本地链的 Alice 向 Bob 转 2.5 YD，交易位于第 70 块，code 0，Gas 47314/200000。Alice bank 余额 897.5 YD，Bob 102.5 YD；验证者活跃，自质押 100 YD，佣金 10%。正常停止并重启后已验证历史交易及余额仍可查询。截图在聊天中验收，仓库不包含原账本或密钥。

## 实现说明

`chain/`：官方 Go 应用及模块；`scripts/`：项目级构建、初始化、启动与状态验收；`explorer/`：网页及 Python 转发服务。节点/区块/交易使用 RPC，账户余额及质押查询由 Python 以固定参数列表调用 CLI。金额使用 BigInt 按六位小数换算，保留原始 uyd。Python 仅依赖标准库。

测试密钥存储使用 test 后端，不用于真实资产。链数据、私钥、助记词、二进制、缓存均不提交。浏览器不是生产服务。质押数量不包含在 bank 余额里；初始供应量 1100 YD 不代表永久发行上限。
