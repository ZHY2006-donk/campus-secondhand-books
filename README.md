# 书对版 · 校园二手书比选助手

[下载最新完整程序 v1.0.0（ZIP）](https://github.com/ZHY2006-donk/campus-secondhand-books/releases/download/v1.0.0/BookMatch-v1.0.0.zip)　·　[查看运行说明](运行说明.txt)

## 是什么

把分散在同学群、旧书摊和二手平台的 1 至 6 条报价放在一起，先核对指定教材的 ISBN-13，再算标价加另付费用。书号或费用没问清时，先向卖家要信息。程序在本机运行，无需注册。

![书对版主界面，课程书单与四条模拟报价](docs/home.png)

## 给谁用

已经拿到课程书单，准备在校内购买二手教材的学生。尤其适合同名教材有多个版次、不同报价包含的材料不一样的情况。

## 怎么用

1. 使用带 Tk 的 Python 3.10 或更高版本。Windows 解压后双击 `start-windows.cmd`，macOS 或 Linux 在解压目录执行 `python3 BookMatch.pyz`。也可直接运行源码 `python3 app.py`。无第三方包依赖。
2. 首次打开点 **开始比选**。示例中预算 32 元，A 是另一版，B 的 18 元另加 12 元，C 总价 26 元，D 缺书号。可选的是 C 和 B。要填自己的书，点 **新建比选**，无额外费用填 0，费用未知留空。
3. 点 **去询问** 或选中某条合适的报价，点 **复制询问语**，自行粘贴至原聊天窗口。验书时按实物勾选，可另存私人核对单。关掉重开，继续上次进度。

![选中 C 后的逐项比价与验书记录](docs/result.png)

## 去哪下载

仓库的 [Releases](https://github.com/ZHY2006-donk/campus-secondhand-books/releases) 页面，版本 **v1.0.0**，附件 **BookMatch-v1.0.0.zip**。请选完整附件，解压后再运行。仓库内也提供 [单文件程序](BookMatch.pyz) 和 [完整运行说明](运行说明.txt)。

## 已知限制

- 本地单人使用，只保留当前一本书的比选。新建、载入示例会覆盖上一笔。切换书源或返回修改会在确认后清空已勾选项。多个窗口同时打开可能覆盖彼此记录。
- 仅比较所填的 13 位书号，不能确认真伪、库存、配套码是否有效或教材能否替代。书况由本人核实。无聊天、支付、账号或云端同步功能。
- 书单和备注以明文保存在本人用户目录的 `.bookmatch/desk.json`。只用来源代号，不填联系方式。个人 TXT 留给自己，发给卖家用「复制询问语」。
- 书号来自外研社 [第二版](https://heep.fltrp.com/book/detail?id=185) 与 [第三版](https://heep.fltrp.com/book/detail?id=3467) 书目。示例报价、配套材料费用、书况和地点为演示设定，不代表真实在售或学校指定用书。

### 开发与复核

在源码目录运行 `python -m unittest discover -s tests -v`。旧规则对照用 `python tests/trials.py`，重建本地程序用 `python build.py`。本版已在 Linux、Python 3.13.5、Tk 8.6 上验证图形流程。Windows 和 macOS 的启动脚本随包提供，尚未在相应系统实测。
