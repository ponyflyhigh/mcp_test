from fastmcp import FastMCP
import datetime
import requests


mcp = FastMCP()
AMAP_KEY='b541d9c38bc5718f1e1949295273e7ee' 
 
@mcp.tool()
def get_time() -> str:
    """获取当前系统时间"""
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M") 
 

@mcp.tool()
def get_weather(city_name: str) -> str:
    """
    获取指定城市当前天气信息
    参数:
        city_name: 城市中文名 (如“深圳”)
    返回:
        天气描述，如“2025-1-1深圳市：晴，温度35℃，湿度76%，风向：东北，风力：≤3级。”
    """
    url = "https://restapi.amap.com/v3/weather/weatherInfo"
    params = {
        "city": city_name,
        "key": AMAP_KEY
    }
    response = requests.get(url, params=params, timeout=5)
    data = response.json()
    
    live = data["lives"][0]
    # 组装漂亮的文字描述
    result = (
        f"{live['city']}：{live['weather']}，"
        f"温度{live['temperature']}℃，"
        f"湿度{live['humidity']}%，"
        f"风向：{live['winddirection']}，"
        f"风力：{live['windpower']}级。"
        f"时间：{live['reporttime']}"
    )
    return result
  


if __name__ == "__main__":
    mcp.run(transport='stdio')

