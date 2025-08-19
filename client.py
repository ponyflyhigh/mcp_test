import asyncio
from fastmcp import FastMCP
from server import mcp

async def get_time_tool():
    # 为 get_time 工具提供空的参数字典
    result = await mcp.call_tool("get_time", {})
    print(result)

async def get_weather_tool():
    result = await mcp.call_tool("get_weather", {"city_name": "深圳"})
    print(result)

asyncio.run(get_time_tool())
asyncio.run(get_weather_tool())