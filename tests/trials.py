"""开发用的四条演示报价。这里的报价、状况、地点均为模拟数据。"""
TARGET="9787521354249"
offers=[
    ["旧书摊", "9787560098760", "12", "0", "第二版，少量划线"],
    ["社团群", TARGET, "18", "12", "另购配套材料"],
    ["同系群", TARGET, "26", "0", "图书馆，可面交"],
    ["跳蚤群", "", "15", "0", "仅有封面，待补图"]
]
if __name__=="__main__":
    print("只按标价",min(offers,key=lambda r:int(r[2])))
    matches=[r for r in offers if r[1]==TARGET]
    print("同号按标价",min(matches,key=lambda r:int(r[2])))
