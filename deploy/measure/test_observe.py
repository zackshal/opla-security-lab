import unittest
from unittest.mock import patch
import observe


class ObservationTests(unittest.TestCase):
    def setUp(self):
        self.a = dict(run="lab", phase="before", utc=1, ifindex=5, nic="enp5s0",
                      pid=88, programs=[], rx=10, tx=12)
        self.b = dict(self.a, phase="after", utc=2, rx=14, tx=19)
        self.ev = dict(run="lab", interface="enp5s0", sid=9001100, http_status=200,
                       macvtap_removed=True, fdb_unchanged=True)

    def test_absence_does_not_pass(self):
        result = observe.compare(self.a,self.b,self.ev)
        self.assertEqual(result["xdp"],"ABSENT_BOTH")
        self.assertEqual(result["full_live"],"BLOCKED")

    def test_changed_program(self):
        self.b["programs"] = [{"id":3}]
        self.assertEqual(observe.compare(self.a,self.b,self.ev)["xdp"],"CHANGED")

    def test_mismatch(self):
        for key,value in (("ifindex",4),("pid",99),("run","other"),("rx",0),("utc",0)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                observe.compare(self.a,dict(self.b,**{key:value}),self.ev)
        with self.assertRaises(ValueError):
            observe.compare(self.a,self.b,dict(self.ev,fdb_unchanged=False))

    def test_parser(self):
        link='{"ifname":"enp5s0","ifindex":5,"address":"52:54:00:6f:70:01","operstate":"UP","stats64":{"rx":{"packets":1},"tx":{"packets":2}}}'
        with patch.object(observe,"command",side_effect=["["+link+"]","","","88","opla-measure",'[{"xdp":[]}]']):
            self.assertEqual(observe.snapshot("lab","before")["programs"],[])

    def test_scoped_fdb(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for phase in ("before", "after"):
                (root / ("server."+phase)).write_text(
                    "444: vnet12: UP master virbr-opla-ms state UP\n link/ether fe:54:00:6f:70:01 brd ff\n")
            base = "fe:54:00:6f:70:01 dev vnet12 master virbr-opla-ms permanent\n"
            dynamic = "52:54:00:6f:70:01 dev vnet12 master virbr-opla-ms\n"
            (root/"fdb.before").write_text(base)
            after = root/"fdb.after"
            after.write_text(base+dynamic)
            ev = dict(self.ev,fdb_unchanged=False)
            result = observe.compare(self.a,self.b,ev,root)
            self.assertEqual(result["fdb"]["dynamic_server_delta"],1)
            for change in (dynamic.replace("vnet12","vnet13"), dynamic.replace(":01 ",":02 "),
                           dynamic.strip()+" permanent\n", dynamic*2, "foreign\n"):
                after.write_text(base+change)
                with self.assertRaises(ValueError):
                    observe.compare(self.a,self.b,ev,root)
            after.write_text(dynamic)
            with self.assertRaises(ValueError):
                observe.compare(self.a,self.b,ev,root)
