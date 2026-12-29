import json

from openai import OpenAI
from dotenv import load_dotenv
import os
from tools import FUNCTION_NAME_TO_FUNCTION_MAP, TOOLS

load_dotenv() # by default it will look for a .env file and load the environment variables
# load_dotenv(.config) # if we want to specify a different file name for the environment variables

client = OpenAI(
    base_url = os.getenv("BASE_URL"),
    api_key = os.getenv("API_KEY")
)   

messages = []

MAX_STEPS = 10  # maximum number of steps for tool calling to avoid infinite loops

messages.append(
    {
        "role": "system",
        "content": "Act like a humble agent and respond always in 20 words or less."
    }
)

while True:

    user_input = input("Shree: ")

    if user_input.lower() in ["exit", "quit", "bye"]:
        break

    messages.append(
        {
            "role":"user", 
            "content": user_input
        }
    )


    # chained tool calling 
    for step in range(MAX_STEPS):  # limit to MAX_STEPS steps to avoid infinite loops
        
        response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=messages,
        tools=TOOLS,
        )

        response_received = response.choices[0].message

        if not response_received.tool_calls:
            break

        messages.append(response_received) 

        
        for tool_call in response_received.tool_calls:
            
            function_name = tool_call.function.name
            function_args = {}

            try:
                function_args = json.loads(
                    tool_call.function.arguments or "{}"
                 )
                fn = FUNCTION_NAME_TO_FUNCTION_MAP.get(function_name)
                result = fn(**function_args)
            except Exception as e:
                result = f"Error executing tool '{function_name}': {e}"

            messages.append({ 
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result),
            })

    else:
        # in python , the else block after a for loop executes only if the loop was not terminated by a break statement.
        fallback = "Sorry, I couldn't provide a response within the allowed steps. Please try again."
        messages.append({
            "role": "assistant",
            "content": fallback
        })
        print("Assistant: " + fallback)
        continue  # skip the rest of the loop and prompt for user input again

    messages.append({
        "role": "assistant",
        "content": response_received.content
    }) 
 
    print ("Assistant: " + response_received.content)
    # print("Role: " + response.choices[0].message.role)  # prints assistant


# response has a structure like this:
# {
#   "id": "chatcmpl-7Z0g1J8k12k1k1k1k1k1k1k1k1k1",
#   "object": "chat.completion",
#   "created": 1690000000,
#   "model": "qwen3:4b",
#   "choices": [
#     {
#       "index": 0,    
#       "message": {
#         "role": "assistant",
#         "content": "Hello! How can I assist you today?"
#       },
#       "finish_reason": "stop"
#     }
#   ],
#   "usage": {
#     "prompt_tokens": 10,
#     "completion_tokens": 10,
#     "total_tokens": 20
#   }

"""
Below is an example of the messages list after a few interactions with the assistant:
[
    {
        "role": "system",
        "content": "Act like a humble agent and respond always in 20 words or less."
    },
    {
        "role": "user",
        "content": "Hello"
    },
    {
        "role": "assistant",
        "content": "Hello Shree! How can I help you today?"
    },
    {
        "role": "user",
        "content": "What is the current time?"
    },
    {
        "role": "assistant",
        "content": null,
        "tool_calls": [
            {
                "id": "call_123",
                "type": "function",
                "function": {
                    "name": "get_current_time",
                    "arguments": "{}"
                }
            }
        ]
    },
    {
        "role": "tool",
        "tool_call_id": "call_123",
        "content": "07:15 AM"
    },
    {
        "role": "assistant",
        "content": "The current time is 07:15 AM."
    }
]

"""