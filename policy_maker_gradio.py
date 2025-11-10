import os
import sys 
import requests
import json
#from typing import List
#from dotenv import load_dotenv
from bs4 import BeautifulSoup
#from IPython.display import Markdown, display, update_display
from openai import OpenAI
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import gradio as gr

# app = FastAPI()

MODEL = 'llama3.2'
#openai = OpenAI()
openai = OpenAI(base_url='http://localhost:11434/v1', api_key='ollama')


system_prompt = "You are a security consultant for an AI Cybersecurity company. You are able to decide parameters for a policy. \
A policy is a set of rules that the system has to follow for it to be considered as a threat or not a threat \n"
system_prompt += "You should respond in json format as in this example:"
system_prompt+= """
{
    "parameters": [
        {"name": "Number of failed login attempts allowed", "value": "5"},
        {"name": "Ip address location for at risk countries": "value": "Russia,China,Iran"}
    ]
}
"""

def get_parameters_user_prompt(use_case):
    user_prompt = f"Here is the name of the use case {use_case} - "
    user_prompt += "please decide which parameters should be used to create a policy for this use case, respond in JSON format. \n"
    return user_prompt

def get_parameters(use_case):
    response = openai.chat.completions.create(
    	model = MODEL,
    	messages=[
    		{"role":"system", "content":system_prompt},
    		{"role":"user", "content":get_parameters_user_prompt(use_case)}
    	],
        stream=True
    )
    result = ""
    for chunk in response:
        result += chunk.choices[0].delta.content or ""
        yield result
    # result = response.choices[0].message.content
    # print(result)
    # return result

view = gr.Interface(
    fn=get_parameters,
    inputs=[
        gr.Textbox(label="Use case")],
    outputs=[gr.Textbox(label="Parameters:")],
    flagging_mode="never"
)
view.launch()