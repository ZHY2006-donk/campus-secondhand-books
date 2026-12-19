"""用 Python 标准库重建单文件桌面程序。"""
from pathlib import Path
import zipfile
BASE=Path(__file__).resolve().parent
with zipfile.ZipFile(BASE/"BookMatch.pyz","w",compression=zipfile.ZIP_DEFLATED) as archive:
    for src,dest in (("books.py","books.py"),("app.py","__main__.py")):
        archive.write(BASE/src,dest)
print("BookMatch.pyz")
