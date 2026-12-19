#!/bin/sh
cd "$(dirname "$0")" || exit 1
if ! python3 -c 'import sys, tkinter; assert sys.version_info >= (3,10)' 2>/dev/null; then
    echo "需要 Python 3.10 或以上版本，且包含 Tk 图形组件。请查阅运行说明。"
    exit 1
fi
exec python3 BookMatch.pyz
