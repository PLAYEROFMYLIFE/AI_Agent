import json
import re
import os

from agent import CustomerServiceAgent
from op_llm_client import OllamaClient
# agent可使用的工具函数，包含查询数据库、计算器、读取促销信息等功能
from tools.query_product_data import query_by_product_name
from tools.calc import calculate
from tools.read_promotions import read_store_promotions

from openai import OpenAI

from dotenv import load_dotenv
load_dotenv()


#读取config.json文件内容，在这里是决定使用哪一种模型，本地开源模型还是在线模型
def load_config():
    with open('config.json', 'r') as f:
        return json.load(f)


def get_client(config):
    if config['openai'].get('use_model', True):
        return OpenAI(api_key=os.environ.get("API_KEY"), base_url=config['openai']['base_url'])
    else:
        return OllamaClient()


def get_max_iterations(config):
    # 选择使用的模型来确定最大迭代次数，防止agent无限循环
    if config['ollama']['use_model']:
        return config['ollama']['max_iterations']
    elif config['openai']['use_model']:
        return config['openai']['max_iterations']
    else:
        return 10  # 如果没有启用任何模型，可以设置一个默认的迭代次数


def main():
    config = load_config()
    try:
        # 实例化LLM
        client = get_client(config)

        # 实例化Agent
        agent = CustomerServiceAgent(client, config)
    except Exception as e:
        print(f"Error initializing the AI client: {str(e)}")
        print("Please check your configuration and ensure the AI service is running.")
        return

    tools = {
        "query_by_product_name": query_by_product_name,
        "read_store_promotions": read_store_promotions,
        "calculate": calculate,
    }

    # 主循环用于多次用户输入
    while True:
        query = input("输入您的问题或输入 '退出' 来结束: ")
        if query.lower() == '退出' or query.lower() == 'exit':
            break
        # 适配vscode调试时输入框无法输入的问题：如果输入为空或者以 '(' 开头（可能是 vscode 调试时输入框的特殊情况），则跳过本次循环，继续等待用户输入。
        if not query.strip() or query.startswith('('):
            continue 
        iteration = 0
        max_iterations = get_max_iterations(config)
        while iteration < max_iterations:  # 内部循环用于处理每一条 query
        #让 agent通过多次调用工具（如查询数据库），逐步推理出用户问题的答案。
            try:
                result = agent(query)
                #首次query是用户问题，后续query是来自工具执行的结果，result是LLM返回的字符串
                # print(f"result: {result}")
                action_re = re.compile(r'^Action: (\w+): (.*)$')  #编译一个正则表达式，用于匹配 Action: 工具名: 参数 格式的行，如 "Action: query_by_product_name: 足球"
                actions = [action_re.match(a) for a in result.split('\n') if action_re.match(a)]  #将 result 按换行符 \n 拆分成多行，对每一行，尝试用 action_re 匹配，只保留成功匹配的 Match 对象，组成列表 actions。
                if actions:    #如果 LLM 输出了至少一个 Action: 指令，进入工具调用流程。
                    action_parts = result.split("Action:", 1)[1].strip().split(": ", 1)#解析工具名和参数，split("Action:", 1) 表示：以 "Action:" 为分隔符，最多切分成 2 段（1 表示只切一次）。再以 ": "（冒号+空格）为分隔符，最多切 2 段。
                    tool_name = action_parts[0]
                    tool_args = action_parts[1] if len(action_parts) > 1 else ""
                    if tool_name in tools:   #如果工具存在：调用 tools[tool_name](tool_args)（如 query_by_product_name("足球")），将返回结果包装成 "Observation: ..."，作为下一轮输入。
                        try:
                            observation = tools[tool_name](tool_args)
                            query = f"Observation: {observation}"
                        except Exception as e:
                            query = f"Observation: Error occurred while executing the tool: {str(e)}"
                    else:
                        query = f"Observation: Tool '{tool_name}' not found"
                elif "Answer:" in result:    #如果 LLM 输出包含 "Answer:"，认为推理完成。提取 Answer: 之后的内容作为最终回复，打印给用户。
                    print(f"客服回复：{result.split('Answer:', 1)[1].strip()}")
                    break  # 收到答案后结束内部循环
                else:
                    query = "Observation: No valid action or answer found. Please provide a clear action or answer."

            except Exception as e:  #捕获整个推理步骤中的任何异常（如 LLM 调用失败、内存溢出等）。
                print(f"An error occurred while processing the query: {str(e)}")
                print("Please check your configuration and ensure the AI service is running.")
                break

            iteration += 1

        if iteration == max_iterations:
            print("Reached maximum number of iterations without a final answer.")


if __name__ == "__main__":
    main()
