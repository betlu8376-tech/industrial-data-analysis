import os

from langchain_deepseek import ChatDeepSeek
from langchain_core.messages import SystemMessage, HumanMessage


key=os.getenv("DEEPSEEK_API_KEY")
model=ChatDeepSeek(model="deepseek-flash",api_key=key)

human_message = HumanMessage(content="根据用户给出的数据计算故障率，列出算式，结果保留两位小数。")
system_message=SystemMessage(content="共有 10,000 条记录，其中 339 条发生故障，总体故障率是多少？")
messages=[human_message, system_message]


response = model.invoke(messages)
print(type(response).__name__)
print(response.content)