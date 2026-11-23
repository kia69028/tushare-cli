# tushare-cli

一个调用 [Tushare Pro](https://tushare.pro) 金融数据 API 的命令行工具。

## 安装

```bash
pip install -e .
```

依赖:`tushare`、`click`、`tabulate`。

## 配置

```bash
export TUSHARE_TOKEN=<你的 token,从 https://tushare.pro 用户中心获取>
```

## 用法

```bash
tushare <api_name> [key=value ...] [--table] [--head N]
```

**示例**

```bash
# 列出活跃股票
tushare stock_basic list_status=L fields=ts_code,name,industry

# 单只股票日 K 线
tushare daily ts_code=000001.SZ start_date=20240601 end_date=20240610

# 只看前 5 行
tushare daily_basic trade_date=20240610 --head 5

# 表格输出便于终端浏览
tushare stock_basic list_status=L fields=ts_code,name,industry --table

# JSON 输出便于管道处理（默认）
tushare trade_cal exchange=SSE start_date=20240601 end_date=20240605 | jq '.[0:3]'
```

参数以 `key=value` 形式提供,值原样传给 Tushare SDK(列表型字段如 `fields`、`ts_code` 用逗号分隔即可)。

## 可用 API

理论上任何 Tushare Pro 接口都可以调用,完整列表见 https://tushare.pro/document/2 。

常用接口:`stock_basic`、`daily`、`daily_basic`、`weekly`、`monthly`、`index_daily`、`fund_daily`、`trade_cal`、`adj_factor` 等。
