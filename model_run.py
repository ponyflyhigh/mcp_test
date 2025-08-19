import json
import os
import asyncio
from fastmcp import Client
import openai
from typing import List, Dict, Any

class AIFunctionCaller:
    def __init__(self, script_path: str):
        self.script_path = script_path
        self.mcp_client = Client(script_path)
        self.openai_client = openai.OpenAI(
            base_url='https://dashscope.aliyuncs.com/compatible-mode/v1',
            api_key=os.getenv("DASHSCOPE_API_KEY"),
        )
        self.messages = []
        
    async def get_available_tools(self):
        """获取可用工具列表"""
        async with self.mcp_client:
            tools_result = await self.mcp_client.list_tools()
            tools = [
                {
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description,
                        "parameters": tool.inputSchema if hasattr(tool, 'inputSchema') else {}
                    }
                }
                for tool in tools_result
            ]
            return tools
    
    async def call_tool(self, tool_name: str, arguments: Dict[str, Any]):
        """调用指定的MCP工具"""
        async with self.mcp_client:
            try:
                result = await self.mcp_client.call_tool(tool_name, arguments)
                return result
            except Exception as e:
                return {"error": str(e)}
    
    async def chat_with_ai(self, user_input: str = None):
        """与AI进行对话，让AI决定是否需要调用工具"""
        # 如果有用户输入，添加到消息历史中
        if user_input:
            self.messages.append({
                "role": "user",
                "content": user_input
            })
        
        # 获取可用工具
        tools = await self.get_available_tools()
        
        # 调用大模型
        response = self.openai_client.chat.completions.create(
            model='qwen-plus',  # 或者使用 qwen-max
            messages=[
                {
                    "role": "system",
                    "content": "你是一个智能助手，可以根据用户问题决定是否需要调用工具。如果需要调用工具，请使用function_call，否则直接回答用户问题。"
                }
            ] + self.messages,
            tools=tools if tools else None,
            tool_choice="auto"
        )
        
        choice = response.choices[0]
        
        # 检查是否有工具调用
        if choice.message.tool_calls:
            # 执行工具调用
            tool_calls = choice.message.tool_calls
            print("工具调用：", tool_calls)
            self.messages.append({
                "role": "assistant",
                "content": choice.message.content or "",
                "tool_calls": [
                    {
                        "id": tool_call.id,
                        "function": {
                            "name": tool_call.function.name,
                            "arguments": tool_call.function.arguments
                        },
                        "type": "function"
                    }
                    for tool_call in tool_calls
                ]
            })
            
            # 执行所有工具调用
            for tool_call in tool_calls:
                function_name = tool_call.function.name
                try:
                    function_args = json.loads(tool_call.function.arguments)
                except json.JSONDecodeError:
                    function_args = {}
                
                # 调用MCP工具
                tool_response = await self.call_tool(function_name, function_args)
                
                # 将工具响应添加到消息历史
                self.messages.append({
                    "role": "tool",
                    "name": function_name,
                    "content": json.dumps(tool_response) if isinstance(tool_response, (dict, list)) else str(tool_response),
                    "tool_call_id": tool_call.id
                })
            
            # 再次调用AI，让它基于工具结果生成最终回复
            return await self.chat_with_ai()
        else:
            # 没有工具调用，直接返回AI的回复
            self.messages.append({
                "role": "assistant",
                "content": choice.message.content
            })
            return choice.message.content
    
    async def interactive_chat(self):
        """启动交互式聊天"""
        print("欢迎使用AI助手！输入 'quit' 退出。")
        print("-" * 40)
        
        while True:
            try:
                user_input = input("\n请输入您的问题: ").strip()
                if user_input.lower() in ['quit', 'exit', '退出']:
                    print("再见！")
                    break
                
                if not user_input:
                    continue
                
                print("思考中...")
                response = await self.chat_with_ai(user_input)
                print(f"助手: {response}")
                
            except KeyboardInterrupt:
                print("\n再见！")
                break
            except Exception as e:
                print(f"发生错误: {e}")

# 使用示例
async def main():
    # 创建AI助手实例
    ai_caller = AIFunctionCaller(r"C:\Users\pony\Desktop\mcp_test\server.py")# 需更换为具体路径
    
    # 启动交互式聊天
    await ai_caller.interactive_chat()

if __name__ == "__main__":
    asyncio.run(main())