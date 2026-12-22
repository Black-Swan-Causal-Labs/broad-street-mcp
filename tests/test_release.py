import json, pathlib, unittest, asyncio, sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from broad_street_mcp import server as s

class Release(unittest.TestCase):
    def test_parity(self):
        expected=json.loads(pathlib.Path(__file__).with_name("frontages.json").read_text())
        self.assertEqual([[r["straight_pump"],r["street_pump"],r["deaths"]] for r in s.assignments()],expected)
        self.assertEqual(len(expected),321)
        self.assertEqual(len(s.front_id),578)
        self.assertEqual(sum(r["deaths"] for r in s.assignments()),578)
        self.assertEqual(sum(s.compare_pump_proximity(i)["street"] for i in range(1,14)),578)
        self.assertEqual(s.get_daily_mortality()["deaths"],616)
        self.assertEqual(s.get_street_network()["total"],478)
        self.assertEqual(s.get_mapped_deaths(550)["next_offset"],None)
        with self.assertRaises(ValueError): s.get_street_network(-1)
        with self.assertRaises(ValueError): s.compare_pump_proximity(14)

    def test_wire(self):
        asyncio.run(self.wire())

    async def wire(self):
        params=StdioServerParameters(command=sys.executable,args=["-m","broad_street_mcp.server"])
        async with stdio_client(params) as streams, ClientSession(*streams) as client:
            await client.initialize()
            tools=(await client.list_tools()).tools
            self.assertEqual(len(tools),8)
            for tool in tools:
                self.assertTrue(tool.annotations.readOnlyHint)
                result=await client.call_tool(tool.name,{})
                self.assertFalse(result.isError)
                self.assertTrue(result.content)
                if tool.name=="compare_pump_proximity":
                    data=json.loads(result.content[0].text)
                    self.assertEqual([data[k] for k in ("straight","street","both","changed_all_pumps")],[362,376,347,86])
            self.assertTrue((await client.call_tool("get_mapped_deaths",{"limit":101})).isError)
