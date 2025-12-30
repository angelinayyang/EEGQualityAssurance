from flask import Flask, render_template, request

# load the large language model file
from llama_cpp import Llama
LLM = Llama(model_path="../test_scripts/llama-2-7b-chat.Q2_K.gguf")

app = Flask(__name__)

@app.route('/')
def index():
    prompt = request.args.get("prompt")
    if not prompt or not prompt.strip():
        return {"error": f"invalid prompt \"{prompt}\""}
    print("REQ:", prompt)
    # generate a response with a higher token limit (e.g., 2048 tokens) and a set temperature
    output = LLM(prompt, max_tokens=2048, temperature=0.2) # 4096 is the max context window

    # display the response
    resp = output["choices"][0]["text"]

    print("RESP:", resp)
    return {"response": resp.strip(), "status": "success"}

if __name__ == "__main__":
    app.run(host="0.0.0.0")