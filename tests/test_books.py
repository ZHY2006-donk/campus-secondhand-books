"""python -m unittest discover -s tests -v"""
from pathlib import Path
from tempfile import TemporaryDirectory
import random
import unittest
import books as b

class BookTests(unittest.TestCase):
    def setUp(self):
        self.s=b.fresh()

    def status(self,i):
        return next(r['status'] for r in b.compare(self.s) if r['i']==i)

    def test_case(self):
        result=b.compare(self.s)
        self.assertEqual([r["letter"] for r in result],list("CBDA"))
        self.assertEqual([r["total"] for r in result],[2600,3000,1500,1200])
        self.assertEqual([r["status"] for r in result],[b.OK,b.OK,b.MISSING,b.DIFF])

    def test_book_numbers(self):
        self.assertEqual(b.isbn13(" 978-7-5213-5424-9 "),"9787521354249")
        self.assertEqual(b.isbn13("978 7 5600 9876 0"),"9787560098760")
        for code in ("9787521354240","978-123","1234567890128","978752135424X",""):
            self.assertIsNone(b.isbn13(code))

    def test_invalid_target(self):
        self.s["isbn"]="9787521354240"
        with self.assertRaises(ValueError):
            b.prepare(self.s)
        self.assertEqual(self.s["stage"],"edit")

    def test_wrong_offer(self):
        self.s["rows"][2][1]="9787521354240"
        self.assertEqual(self.status(2),b.WRONG)
        b.prepare(self.s)
        self.assertEqual(self.s["pick"],1)

    def test_missing_cost_not_free(self):
        self.s["rows"][1][3]=""
        self.assertEqual(self.status(1),b.EXTRA)
        self.s.update(pick=1)
        self.assertIn("运费",b.prompt(self.s))

    def test_over_budget(self):
        self.s["budget"]="25.99"
        b.prepare(self.s)
        self.assertIsNone(self.s["pick"])
        self.assertEqual(self.status(2),b.OVER)

    def test_exact_budget(self):
        self.s["budget"]="26.00"
        b.prepare(self.s)
        self.assertEqual(self.s["pick"],2)
        self.assertEqual(self.status(1),b.OVER)

    def test_same_total_order(self):
        self.s["rows"][1][3]="8"
        b.prepare(self.s)
        self.assertEqual(self.s["pick"],1)

    def test_info_changes_rank(self):
        self.s["rows"][3][1]=self.s["isbn"]
        b.prepare(self.s)
        self.assertEqual(self.s["pick"],3)

    def test_price(self):
        for x in ("-1","1e2","1.234","10000","","a","NaN"):
            with self.assertRaises(ValueError):
                b.cents(x)
        self.assertEqual(b.cents("0.01"),1)
        self.assertEqual(b.cents("18.9"),1890)

    def test_free(self):
        self.s["rows"][2][2]="0"
        self.s["budget"]="0"
        b.prepare(self.s)
        self.assertEqual(b.select(self.s)["total"],0)

    def test_inquiry_and_notes(self):
        b.prepare(self.s)
        self.s["checks"][1]=True
        text=b.prompt(self.s)
        for t in ("图书馆","同系群","社团群","32.00"):
            self.assertNotIn(t,text)
        self.assertIn("[已核]",b.note_text(self.s))
        self.s.update(pick=3,checks=[False]*3)
        self.assertIn("条码",b.prompt(self.s))

    def test_roundtrip(self):
        with TemporaryDirectory() as tmp:
            file=Path(tmp)/'app'/'desk.json'
            self.assertEqual(b.load(file),self.s)
            b.prepare(self.s)
            self.s["checks"][0]=True
            b.save(file,self.s)
            self.assertEqual(b.load(file),self.s)
            file.write_text("{}",encoding="utf-8")
            with self.assertRaises(ValueError):
                b.load(file)

    def test_limits(self):
        s=b.fresh(False)
        with self.assertRaises(ValueError):
            b.compare(s)
        self.s["rows"]*=2
        with self.assertRaises(ValueError):
            b.compare(self.s)

    def test_generated_1000(self):
        rng=random.Random(2026)
        for _ in range(1000):
            s=b.fresh()
            budget=rng.randrange(5001)
            s["budget"]=b.yuan(budget)
            s["rows"]=[]
            expected=[]
            for i in range(rng.randint(1,6)):
                code=rng.choice([s["isbn"],"9787560098760","",s["isbn"],"123"])
                p=rng.randrange(5001)
                e=rng.choice([None,0,rng.randrange(1500)])
                s["rows"].append([str(i),code,b.yuan(p),"" if e is None else b.yuan(e),""])
                if code==s["isbn"] and e is not None and p+e<=budget:
                    expected.append((p+e,i))
            b.prepare(s)
            self.assertEqual(s["pick"],min(expected)[1] if expected else None)
            self.assertEqual([(r["total"],r["i"]) for r in b.compare(s) if r["status"]==b.OK],sorted(expected))

if __name__=="__main__":
    unittest.main()
