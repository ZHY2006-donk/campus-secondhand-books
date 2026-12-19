"""书对版的本地比选逻辑。所有金额用整数分表示。"""
import json
import os
import re
from pathlib import Path
from copy import deepcopy
from tempfile import NamedTemporaryFile

SAMPLE = {
    "title": "现代大学英语 精读1（第三版）", "isbn": "9787521354249", "budget": "32",
    "rows": [["旧书摊","9787560098760","12","0","第二版，少量划线"],
             ["社团群","9787521354249","18","12","另购配套材料"],
             ["同系群","9787521354249","26","0","图书馆，可面交"],
             ["跳蚤群","","15","0","仅有封面，待补图"]],
    "stage": "edit", "demo": True, "pick": None, "checks": [False]*3
}
CHECKS = ("书号、册次和版次与书单相符", "无缺页，笔记不影响阅读", "配套材料及总价已确认")
OK, OVER, DIFF, MISSING, WRONG, EXTRA = "预算内", "超预算", "书号不同", "缺书号", "书号有误", "费用待定"

def fresh(demo=True):
    s=deepcopy(SAMPLE)
    if not demo:
        s.update(title="",isbn="",budget="",rows=[["","","","",""]],demo=False)
    return s

def isbn13(text):
    """清理常用分隔符，检查前缀、长度和 ISBN-13 校验位。不是联网验真。"""
    number=re.sub(r"[\s\-‐‑–—－]","",text)
    if not re.fullmatch(r"97[89][0-9]{10}",number):
        return None
    check=sum(int(ch)*(1 if i%2==0 else 3) for i,ch in enumerate(number))
    return number if check%10==0 else None

def cents(value,label="金额"):
    text=value.strip()
    if not re.fullmatch(r"[0-9]{1,4}(?:\.[0-9]{1,2})?",text):
        raise ValueError(f"{label}请填 0 至 9999.99，最多两位小数")
    a,_,b=text.partition(".")
    return int(a)*100+int(b.ljust(2,"0"))

def yuan(amount):
    if amount is None:
        return "待定"
    return f"{amount//100}.{amount%100:02d}"

def compare(s):
    """缺失的 ISBN 或附加费单列，绝不推定匹配或免费。"""
    title=s["title"].strip()
    if not title or len(title)>36 or not title.isprintable():
        raise ValueError("请填写书名与版次，最多 36 个可见字符")
    target=isbn13(s["isbn"])
    if not target:
        raise ValueError("请核对书单 ISBN，需 13 位且校验位正确")
    budget=cents(s["budget"],"总预算")
    if not 1<=len(s["rows"])<=6:
        raise ValueError("每次请比较 1 至 6 条书源")
    records=[]
    for i,row in enumerate(s["rows"]):
        alias,number,price,extra,note=[v.strip() for v in row]
        letter=chr(65+i)
        if not alias or len(alias)>8 or not alias.isprintable():
            raise ValueError(f"书源 {letter} 请填 1 至 8 字的来源简称")
        if len(note)>30 or (note and not note.isprintable()):
            raise ValueError(f"书源 {letter} 备注最多 30 个可见字符")
        p=cents(price,letter+" 标价")
        fee=cents(extra,letter+" 另付") if extra else None
        total=None if fee is None else p+fee
        code=isbn13(number)
        if not number:
            status=MISSING
        elif not code:
            status=WRONG
        elif code!=target:
            status=DIFF
        elif total is None:
            status=EXTRA
        elif total>budget:
            status=OVER
        else:
            status=OK
        records.append(dict(i=i,letter=letter,alias=alias,note=note,code=code,
                            price=p,extra=fee,total=total,status=status))
    # 同价按原录入顺序展示，合格选项均可手动选择。
    return sorted(records,key=lambda r:([OK,OVER,MISSING,WRONG,EXTRA,DIFF].index(r["status"]),
                                         r["total"] if r["total"] is not None else 10**8,r["i"]))

def select(s):
    return next((r for r in compare(s) if r["i"]==s["pick"]),None)

def prepare(s):
    ranked=compare(s)
    choice=next((r for r in ranked if r["status"]==OK),None)
    s.update(pick=choice["i"] if choice else None,checks=[False]*3,stage="done")

def prompt(s):
    """面向卖家的文本不含预算、其他报价、来源或个人备注。"""
    r=select(s)
    if r is None:
        raise ValueError("请先选择一条书源")
    book=f"《{s['title'].strip()}》（ISBN {isbn13(s['isbn'])}）"
    hi=f"你好，我在找{book}。"
    if r["status"] in (WRONG,MISSING):
        return hi+"麻烦发一下实书背面条码和版权页照片，可以再确认一下配套材料与另付费用吗？"
    if r["status"]==EXTRA:
        return hi+f"标价 {yuan(r['price'])} 元，请问还要补买材料或另付运费吗？"
    if r["status"]!=OK:
        raise ValueError("这条报价暂不适合约书")
    return (hi+f"这本标价 {yuan(r['price'])} 元，还在吗？请问有无缺页、较多笔记或缺失的配套材料？"
            "方便发版权页和内页照片吗？如果合适，可以约在校内公共地点验书。")

def note_text(s):
    r=select(s)
    if not r:
        raise ValueError("请先选中书源")
    parts=["书对版 · 个人核对单",s["title"].strip(),"目标 ISBN "+isbn13(s["isbn"]),
           r["letter"]+" · "+r["alias"],"标价 "+yuan(r["price"])+" 元，另付 "+yuan(r["extra"])+
           "，合计 "+yuan(r["total"]),"备注 "+(r["note"] or "无"),"","可复制的询问语",prompt(s)]
    if r["status"]==OK:
        parts.extend(["","验书记录"]+[("[已核] " if b else "[待核] ")+t for b,t in zip(s["checks"],CHECKS)])
    parts.append("仅供本人核对，不代表卖家已确认或交易已完成。")
    return "\n".join(parts)

def save(path,s):
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    with NamedTemporaryFile("w",dir=path.parent,encoding="utf-8",delete=False) as f:
        tmp=Path(f.name)
        json.dump(s,f,ensure_ascii=False,indent=2)
    try:
        os.replace(tmp,path)
    finally:
        tmp.unlink(missing_ok=True)

def load(path):
    path=Path(path)
    if not path.exists():
        return fresh()
    s=json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(s,dict) or not SAMPLE.keys()<=s.keys():
        raise ValueError("不完整的存档")
    rows=s["rows"]
    if not (isinstance(rows,list) and 1<=len(rows)<=6 and
            all(isinstance(r,list) and len(r)==5 and all(isinstance(t,str) for t in r) for r in rows)
            and (s["pick"] is None or type(s["pick"]) is int and 0<=s["pick"]<len(rows))
            and s["stage"] in ("edit","done") and type(s["demo"]) is bool
            and all(isinstance(s[k],str) for k in ("title","isbn","budget"))
            and isinstance(s["checks"],list) and len(s["checks"])==3
            and all(type(x) is bool for x in s["checks"])):
        raise ValueError("存档格式有误")
    if s["stage"]=="done":
        r=select(s)
        if (r and r["status"] in (OVER,DIFF)) or (any(s["checks"]) and (not r or r["status"]!=OK)):
            raise ValueError("选中项无效")
    return s
