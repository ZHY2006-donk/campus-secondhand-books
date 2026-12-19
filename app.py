"""书对版 · 标准库桌面应用。运行 python app.py。"""
from pathlib import Path
import tkinter as tk
from tkinter import font, messagebox, filedialog
from books import (fresh, isbn13, cents, yuan, compare, select, prepare, prompt, note_text,
                   save, load, OK, OVER, DIFF, MISSING, WRONG, EXTRA, CHECKS)

BG, PAPER, INK, MUTED = "#f3f4f9", "#ffffff", "#202845", "#606983"
BORDER, PINE, MINT, AMBER = "#dae0ed", "#324593", "#e9edff", "#ffce77"
PALE, RED = "#f7f8fc", "#aa3e24"

class App:
    W,H = 1120,720
    def __init__(self, root, path=None):
        self.root = root
        self.path = path or Path.home()/".bookmatch"/"desk.json"
        root.title("书对版  ·  校园二手书比选助手   v1.0")
        self.scale = min(1.0, (root.winfo_screenwidth()-36)/self.W, (root.winfo_screenheight()-78)/self.H)
        self.canvas = tk.Canvas(root, width=self.u(self.W),height=self.u(self.H),
                                bg=BG, highlightthickness=0, bd=0)
        self.canvas.pack()
        root.resizable(False, False)
        fonts = set(font.families(root))
        self.family = next((x for x in ("Microsoft YaHei UI","Microsoft YaHei","PingFang SC",
                                        "Noto Sans CJK SC","WenQuanYi Micro Hei") if x in fonts), "TkDefaultFont")
        self.num = next((x for x in ("Segoe UI","Helvetica Neue","Liberation Sans") if x in fonts),self.family)
        self.entries, self.actions, self.vars = {},{},[]
        self.save_item=None
        self.notice=None
        self.readonly=False
        try:
            self.s=load(self.path)
        except (ValueError,OSError,KeyError,TypeError):
            self.s=fresh(False)
            self.readonly=True
            messagebox.showwarning("无法读取上次的比选",f"旧文件已保留。请先导出本次结果，关闭后检查 {self.path}。本次不自动保存。",parent=root)
        self.render()
        root.protocol("WM_DELETE_WINDOW", self.close)
        root.bind("<Return>",lambda e:self.submit() if self.s["stage"]=="edit" else None)

    def u(self,n):
        return round(n*self.scale)

    def f(self,size,bold=False,num=False):
        return (self.num if num else self.family, -max(9,self.u(size)), "bold" if bold else "normal")

    def txt(self,x,y,value,size=15,color=INK,bold=False,anchor="w",num=False,**kw):
        return self.canvas.create_text(self.u(x),self.u(y),text=value,fill=color,anchor=anchor,
                                       font=self.f(size,bold,num),**kw)

    def box(self,x,y,w,h,r=10,fill=PAPER,line="",**kw):
        pts = (x+r,y,x+w-r,y,x+w,y,x+w,y+r,x+w,y+h-r,x+w,y+h,x+w-r,y+h,
               x+r,y+h,x,y+h,x,y+h-r,x,y+r,x,y)
        return self.canvas.create_polygon(*map(self.u,pts),smooth=True,splinesteps=18,
                                          fill=fill,outline=line,**kw)

    def oval(self,x,y,r,color,**kw):
        return self.canvas.create_oval(self.u(x-r),self.u(y-r),self.u(x+r),self.u(y+r),
                                       fill=color,outline="",**kw)

    def line(self,pts,color=BORDER,width=1,**kw):
        return self.canvas.create_line(*map(self.u,pts),fill=color,width=max(1,self.u(width)),**kw)

    def button(self,key,x,y,w,h,label,command,kind="soft",size=15):
        # 用可聚焦的 Tk 按钮承接键盘与鼠标操作，外框由画布绘制。
        fill,fg,hover,edge={
            "soft":(MINT,PINE,"#dbe2ff",""),"white":(PAPER,INK,PALE,BORDER),
            "link":(PAPER,PINE,MINT,""),"primary":(PINE,PAPER,"#23367b",""),
            "dim":(PALE,MUTED,"#fce5d9",""),"due":("#fff1d7","#955106","#ffe4af",""),
            "chosen":(PINE,PAPER,"#253777",""),"off":(PALE,MUTED,"#e8eaf3","")}[kind]
        self.box(x,y,w,h, min(10,h//3),fill,edge)
        b=tk.Button(self.canvas,text=label,font=self.f(size,True),bg=fill,fg=fg,relief="flat",
                    activebackground=hover,activeforeground=fg,highlightthickness=0,bd=0,
                    padx=0,pady=0,cursor="hand2",command=command,takefocus=1)
        b.bind("<Enter>",lambda e:b.config(bg=hover))
        b.bind("<Leave>",lambda e:b.config(bg=fill))
        b.bind("<FocusIn>",lambda e:b.config(highlightthickness=1, highlightcolor="#d68b25"))
        b.bind("<FocusOut>",lambda e:b.config(highlightthickness=0))
        self.canvas.create_window(self.u(x+w/2),self.u(y+h/2),window=b,
                                  width=self.u(w-6),height=self.u(h-4))
        self.actions[key]=b

    def field(self,key,x,y,w,h,value,assign,number=False):
        border=self.box(x,y,w,h,7,PALE,BORDER)
        v=tk.StringVar(self.root,value=value)
        self.vars.append(v)
        ent=tk.Entry(self.canvas,textvariable=v,relief="flat",borderwidth=0,bg=PALE,
                     selectbackground=PINE,selectforeground=PAPER,insertbackground=PINE,
                     fg=INK,justify="right" if number else "left",highlightthickness=0,
                     font=self.f(14 if number and w<100 else 16,number,number))
        self.canvas.create_window(self.u(x+w/2),self.u(y+h/2),window=ent,
                                  width=self.u(w-10 if number else w-18),height=self.u(h-6))
        ent.bind("<FocusIn>",lambda e:self.canvas.itemconfig(border,outline=PINE))
        ent.bind("<FocusOut>",lambda e:self.canvas.itemconfig(border,outline=BORDER))
        def onwrite(*args):
            assign(v.get())
            self.changed()
        v.trace_add("write",onwrite)
        self.entries[key]=ent

    def persist(self):
        try:
            if self.readonly:
                raise OSError
            save(self.path,self.s)
            status, color = "已存至本机", PINE
        except OSError:
            status,color="未保存，请导出", RED
        if self.save_item:
            self.canvas.itemconfig(self.save_item,text=status,fill=color)
        return color==PINE

    def close(self):
        if self.persist() or messagebox.askyesno("保存失败","本次更改未保存。仍要退出吗？",parent=self.root):
            self.root.destroy()

    def changed(self):
        self.s.update(demo=False,checks=[False]*3,pick=None)
        self.canvas.itemconfig(self.mode,text="我的书单")
        self.persist()
        self.summary()

    def reset(self,demo):
        if not messagebox.askyesno("载入示例" if demo else "新建比选",
                "将替换当前教材、全部报价及验书记录。需要留存请先另存核对单。确定继续吗？",parent=self.root):
            return
        self.s=fresh(demo)
        self.render()
        if not demo:
            self.entries["title"].focus_set()

    def change_rows(self,i=None):
        if i is None:
            self.s["rows"].append([""]*5)
        else:
            if any(self.s["rows"][i]) and not messagebox.askyesno(
                "删除书源",f"确定移除书源 {chr(i+65)} 吗？其余书源将重新编号。",parent=self.root):
                return
            self.s["rows"].pop(i)
        self.s["demo"]=False
        self.render()
        if i is None:
            self.entries[len(self.s["rows"])-1,0].focus_set()

    def submit(self):
        if self.s["stage"]!="edit":
            return
        try:
            prepare(self.s)
        except ValueError as exc:
            self.notify(str(exc),RED)
            return
        self.render()

    def leave_checks(self):
        return not any(self.s["checks"]) or messagebox.askyesno(
            "清除验书记录","切换书源或修改报价会清除这条书源的验书勾选。是否继续？",parent=self.root)

    def choose(self,i):
        if i!=self.s["pick"] and self.leave_checks():
            self.s.update(pick=i,checks=[False]*3)
            self.render()

    def back(self):
        if self.leave_checks():
            self.s.update(stage="edit",checks=[False]*3,pick=None)
            self.render()

    def check(self,i):
        self.s["checks"][i]=not self.s["checks"][i]
        self.render()

    def copy(self):
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(prompt(self.s))
            self.root.update_idletasks()
            self.notify("询问语已复制，请到原渠道粘贴并自行发送。")
        except tk.TclError:
            self.notify("剪贴板不可用，请另存核对单。",RED)

    def export(self):
        path=filedialog.asksaveasfilename(parent=self.root,defaultextension=".txt",
                    filetypes=[("文本文件","*.txt")],initialfile="书对版-个人核对单.txt")
        if path:
            try:
                Path(path).write_text(note_text(self.s),encoding="utf-8-sig")
                self.notify("个人核对单已另存，含本人备注，请妥善保管。")
            except OSError:
                self.notify("无法写入，请换个目录。",RED)

    def notify(self,value,color=PINE):
        self.canvas.itemconfig(self.notice,text=value,fill=color)

    def books(self,x,y,z):
        def poly(pts,color):
            points=[self.u(v*z+(x if i%2==0 else y)) for i,v in enumerate(pts)]
            self.canvas.create_polygon(*points,fill=color,outline="")
        for tx,ty,col in [(0,68,"#ffb067"),(9,40,"#8ab8ff"),(1,12,"#ffda86")]:
            self.box(x+tx*z,y+ty*z,96*z,27*z,6*z,col)
            self.box(x+(tx+11)*z,y+(ty+4)*z,86*z,18*z,6*z,"#fff7df")
            self.line([x+(tx+24)*z,y+(ty+13)*z,x+(tx+91)*z,y+(ty+13)*z],"#e4d5aa",1)
        poly([66,16,81,16,81,47,74,40,66,47],"#ee7350")
        for a,b,r in [(6,-2,6),(109,12,4),(-9,55,5)]:
            poly([a-r,b,a-1,b-1,a,b-r*1.5,a+1,b-1,a+r,b,a+1,b+1,a,b+r*1.5,a-1,b+1],AMBER)

    def short(self,value,n):
        return value if len(value)<=n else value[:n-1]+"…"

    def render(self):
        for widget in self.canvas.winfo_children():
            widget.destroy()
        self.canvas.delete("all")
        self.vars.clear()
        self.entries.clear()
        self.actions.clear()
        self.box(0,0,self.W,76,0,PAPER)
        self.line([0,76,self.W,76])
        self.box(35,16,44,44,12,PINE)
        self.line([46,29,46,48,56,51,56,32,46,29],"#ffffff",2)
        self.line([68,29,68,48,58,51,58,32,68,29],"#ffffff",2)
        self.line([64,26,64,38],AMBER,3)
        self.txt(90,37,"书对版",25,INK,True)
        self.txt(184,40,"BOOKMATCH",14,PINE,True,num=True)
        self.line([299,28,299,49])
        self.txt(318,39,"校园二手书比选助手",15,MUTED)
        self.oval(728,39,4,"#478562")
        self.save_item=self.txt(740,39,"",13,PINE)
        self.button("demo",854,19,102,38,"载入示例",lambda:self.reset(True),"white",14)
        self.button("new",968,19,116,38,"＋ 新建比选",lambda:self.reset(False),"soft",14)
        edit=self.s["stage"]=="edit"
        self.txt(36,117,"核对书源" if edit else "比选结果",28,INK,True)
        self.box(169,102,84,30,15,"#ffedcc")
        self.mode=self.txt(211,117,"模拟报价" if self.s["demo"] else "我的书单",13,"#854c13",True,"center")
        self.txt(271,119,"先按书单核对 ISBN，再比较拿到书一共要花多少钱。" if edit else
                 self.short(self.s["title"].strip(),24)+"    /    预算 ¥ "+yuan(cents(self.s["budget"])),15,MUTED)
        self.txt(1082,119,"01   录入书单与报价" if edit else "02   选书与面交核对",14,PINE,True,"e")
        self.box(36,156,716,510,17,PAPER,BORDER)
        self.box(772,156,312,510,17,PAPER,BORDER)
        self.box(772,156,312,142,17,PINE)
        self.box(772,255,312,43,0,PINE)
        self.books(977,192,.77)
        self.notice=self.txt(38,692,"",14)
        self.txt(1084,692,"仅保留本次比选    /    离线使用    /    v1.0",13,MUTED,False,"e")
        if edit:
            self.draw_edit()
        else:
            self.draw_done()
        self.persist()

    def draw_edit(self):
        self.txt(60,189,"课程书单",19,INK,True)
        self.txt(161,190,"以任课教师发布的书号为准",14,MUTED)
        for x,w,key,title in [(60,285,"title","书名与版次"),(359,218,"isbn","目标 ISBN-13"),(591,136,"budget","总预算（元）")]:
            self.txt(x,226,title,14,MUTED,True)
            self.field(key,x,245,w,42,self.s[key],lambda t,k=key:self.s.__setitem__(k,t),key=="budget")
        self.line([60,308,727,308])
        n=len(self.s["rows"])
        self.txt(60,338,"二手报价",19,INK,True)
        self.txt(158,339,f"{n} / 6 条",14,MUTED)
        if n<6:
            self.button("add",603,320,124,35,"＋ 添加书源",lambda:self.change_rows(),"soft",14)
        else:
            self.txt(725,338,"最多比较 6 条",14,MUTED,False,"e")
        for x,label in [(89,"来源简称"),(200,"书背 ISBN"),(380,"标价"),(460,"另付"),(538,"书况与面交备注")]:
            self.txt(x,378,label,14,MUTED,True)
        step=min(55,241//n)
        h=min(step-6,40)
        for i,row in enumerate(self.s["rows"]):
            y=397+i*step
            self.txt(61,y+h/2,chr(65+i),17,PINE,True,num=True)
            for j,(x,w) in enumerate([(88,103),(199,172),(379,72),(459,71),(538,151)]):
                self.field((i,j),x,y,w,h,row[j],lambda t,j=j,row=row:row.__setitem__(j,t),j in (2,3))
            if n>1:
                self.button(("remove",i),697,y,31,h,"×",lambda i=i:self.change_rows(i),"dim",18)
        if n<=4:
            self.txt(60,633,"另付含补购材料或运费。确认无需另付请填 0，不确定请留空。",14,MUTED)
        self.txt(795,189,"可比书源",15,"#e7ebff",True)
        self.txt(795,270,"书号相同且总价在预算内",13,"#e5ebff")
        self.txt(795,333,"比选规则",18,INK,True)
        for i,(a,b) in enumerate([("核对书号","书号有误或缺失，先索取照片。"),
                                  ("算清总价","标价加另付，空白费用待确认。"),
                                  ("当面验书","核对册次、缺页和配套材料。")]):
            y=379+i*71
            self.oval(809,y,14,MINT)
            self.txt(809,y,str(i+1),14,PINE,True,"center",True)
            self.txt(835,y,a,15,INK,True)
            self.txt(835,y+25,b,13,MUTED)
        self.button("submit",794,594,268,49,"开始比选   →",self.submit,"primary",17)
        self.summary()

    def summary(self):
        self.canvas.delete("summary")
        try:
            records=compare(self.s)
            val=str(sum(r["status"]==OK for r in records))
            self.notify("点击「开始比选」查看每条报价的核对结果。")
        except ValueError as exc:
            val="—"
            self.notify(str(exc),RED)
        self.txt(793,229,val,38,PAPER,True,num=True,tags="summary")
        self.txt(839,236,"/  %d 条"%len(self.s["rows"]),16,"#e7ebff",True,tags="summary")

    def draw_done(self):
        records=compare(self.s)
        target=select(self.s)
        self.txt(59,190,"书源对照",19,INK,True)
        self.txt(154,191,"可选项按总价升序排列",14,MUTED)
        self.button("edit",609,173,118,35,"返回修改",self.back,"white",14)
        self.box(59,218,669,37,7,PALE)
        for x,t in [(74,"书源"),(231,"标价"),(318,"另付"),(417,"总价"),(512,"核对结果"),(660,"操作")]:
            self.txt(x,236,t,14,MUTED,True,"w" if x==74 else "e" if x<500 else "center")
        step=min(78,337//len(records))
        for pos,r in enumerate(records):
            y=258+pos*step+step/2
            chosen=r["i"]==self.s["pick"]
            if chosen:
                self.box(59,y-step/2+2,669,step-4,9,"#f0f3ff")
            status=r["status"]
            self.txt(71,y-10,r["letter"]+"   "+self.short(r["alias"],5),15,INK,True)
            self.txt(71,y+13,r["code"] or ("待核对" if status==WRONG else "未提供"),13,MUTED,num=bool(r["code"]))
            for j,k in enumerate(("price","extra","total")):
                self.txt((231,318,417)[j],y,yuan(r[k]),16 if j<2 else 17,PINE if j==2 else INK,j==2,"e",True)
            shade,col=("#dff3e9","#206349") if status==OK else ("#fff0d0","#82490e") if status in (MISSING,WRONG,EXTRA) else ("#f5e9e6","#9d4630")
            self.box(464,y-15,96,30,15,shade)
            self.txt(512,y,status,14,col,True,"center")
            if status in (OVER,DIFF):
                self.txt(658,y,"暂不选",14,MUTED,False,"center")
            else:
                label="已选中" if chosen else "选这本" if status==OK else "去询问"
                self.button(("pick",r["i"]),602,y-17,112,34,label,lambda i=r["i"]:self.choose(i),
                            "chosen" if chosen else "white",14)
            self.line([60,y+step/2,727,y+step/2],"#e7eaf2")
        self.txt(61,618,"目标 ISBN   "+isbn13(self.s["isbn"]),14,INK,True)
        self.txt(61,642,"书号一致仅代表录入的号码相同，仍需对照实书和课程要求。",14,MUTED)
        good=target and target["status"]==OK
        self.txt(795,189,"当前选择   /   "+target["letter"] if target else "比选提示",15,"#e7ebff",True)
        if good:
            self.txt(793,228,"¥ "+yuan(target["total"]),30 if target["total"]<100000 else 25,PAPER,True,num=True)
            self.txt(795,269,"预算余量  ¥ "+yuan(cents(self.s["budget"])-target["total"]),14,"#e7ebff")
        else:
            self.txt(795,228,"待补信息" if target else "暂无可选",24,PAPER,True)
            self.txt(795,268,"先向卖家核实" if target else "可补充报价或修改书单",14,"#e7ebff")
        if not target:
            self.txt(795,341,"没有合格报价时怎么办？",17,INK,True)
            for k,tip in enumerate(("缺书号或缺费用，点「去询问」。","拿到准确信息后返回修改。","书号不同，先向任课教师确认。","如均超预算，可继续找新书源。")):
                self.txt(795,390+k*39,tip,14,MUTED)
            self.button("retry",794,588,268,46,"返回补充书源",self.back,"primary",16)
            self.notify("暂无预算内且书号、费用均已明确的书源。",RED)
            return
        if good:
            count=sum(self.s["checks"])
            self.txt(795,331,"面交验书",18,INK,True)
            self.txt(1061,331,f"{count} / 3 项",14,PINE,True,"e")
            for i,txt in enumerate(CHECKS):
                checked=self.s["checks"][i]
                self.button(("check",i),794,359+46*i,268,38,("✓  " if checked else "□  ")+txt,
                            lambda i=i:self.check(i),"soft" if checked else "white",14)
            self.notify("三项均已勾选。验书记录仅供本人参考。" if count==3 else
                        "已选 "+target["letter"]+"，请根据实物勾选。询问语需自行发送。")
        else:
            self.txt(795,335,"先核实，再比价",18,INK,True)
            action="请卖家说明有哪些额外费用。" if target["status"]==EXTRA else "请卖家补发条码与版权页照片。"
            self.txt(795,383,action,14,MUTED)
            self.txt(795,420,"确认后点「返回修改」补齐信息，",14,MUTED)
            self.txt(795,447,"再重新比选。",14,MUTED)
            self.notify("该条报价仅供询问，未计入可选书源。")
        self.txt(795,521,"备注  "+self.short(target["note"] or "未填写",14),14,MUTED)
        self.button("copy",794,558,268,44,"复制询问语",self.copy,"primary",16)
        self.button("export",794,611,268,33,"另存个人核对单 · TXT",self.export,"link",14)

if __name__=="__main__":
    root=tk.Tk()
    app=App(root)
    root.mainloop()
