# load the large language model file
from llama_cpp import Llama
from termcolor import colored

def print_rainbow_text(text):
    colors = ["red", "yellow", "green", "cyan", "blue", "magenta"]
    for i, char in enumerate(text):
        color = colors[i % len(colors)]
        print(colored(char, color), end="")
    print()

#####

LLM = Llama(model_path="./llama-2-7b-chat.Q2_K.gguf")

def build_prompt(electrode_result_dict):
    # create a text prompt
    return f"""You are the brains of an EEG Electrode Quality Assurance Testing Device and Head Phantom. 
    
There are a series of neural networks that are diagnosing errors in 21 channels of EEG electrodes, and you will be fed their outputs. 
    
It is your job to provide a predictive diagnosis for the potential defect in the electrode set and a recommendation of how to remedy this in the manufacturing process. 
    
Please use an appropriate tone of voice for such a task. Please skip any formalities or polite remarks / 'thanking' me and cut right to the task. 
    
Everything you respond with will be displayed on-screen. DO NOT thank me for the data. In fact, jump right into your response starting with 'After careful analysis,'. 
    
DO NOT go electrode-by-electrode and explain. You should give a broad summary that covers the electrode set as a whole and potential overall defects. 

DO NOT make up statistics, and do not ignore certain problems while addressing others. Be comprehensive. Add one pun somewhere.

Data: [{", ".join([f'{k}={electrode_result_dict[k]}' for k in electrode_result_dict.keys()])}]."""

def get_response(prompt):
    # generate a response with a higher token limit (e.g., 2048 tokens) and a set temperature
    output = LLM(prompt, max_tokens=2048, temperature=0.2) # 4096 is the max context window

    # display the response
    resp = output["choices"][0]["text"]

    return resp.strip()

def summarize_results(electrode_result_dict, verbose=False):
    prompt = build_prompt(electrode_result_dict)
    if verbose: 
        print_rainbow_text("PROMPT:\n-----")
        print(f"{prompt}")
        print_rainbow_text("-----")
    return get_response(prompt)

def print_results(el_data):
    response = summarize_results(el_data, verbose=True)

    print_rainbow_text("\nRESPONSE:")
    print(response)

if __name__ == "__main__":
    print_results({
        "F7": "RANDOM_NOISE",
        "F3": "PASS",
        "C4": "POPPING"
    })