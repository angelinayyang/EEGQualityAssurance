# load the large language model file
from llama_cpp import Llama
from datetime import datetime
t1 = datetime.now()
LLM = Llama(model_path="./llama-2-7b-chat.Q2_K.gguf")

# create a text prompt
prompt = "Q: You are the brains of an EEG Electrode Quality Assurance Testing Device and Head Phantom. There are a series of neural networks that are diagnosing errors in 21 channels of EEG electrodes, and you will be fed their outputs. It is your job to provide a predictive diagnosis for the potential defect in the electrode set and a recommendation of how to remedy this in the manufacturing process. Please use an appropriate tone of voice for such a task. Please skip any formalities or polite remarks / 'thanking' me and cut right to the task. Everything you respond with will be displayed on-screen. DO NOT thank me for the data. In fact, jump right into your response starting with 'After careful analysis,'. DO NOT go electrode-by-electrode and explain. You should give a broad summary that covers the electrode set as a whole and potential overall defects. Data: [electrode_1=POPPING, electrode_2=PASS, electrode_3=PASS, electrode_4=POOR_CONNECTIVITY, electrode_5=POOR_CONNECTIVITY, electode_6=PASS]. A:"

t2 = datetime.now()

# generate a response with a higher token limit (e.g., 2048 tokens) and a set temperature
output = LLM(prompt, max_tokens=2048, temperature=0.2) # 4096 is the max context window

# display the response
resp = output["choices"][0]["text"]

print(resp.strip())
t3 = datetime.now()
print("FULL TIME DIFFERENCE:", (t3-t1).total_seconds(), "seconds...")
print("POST-LOAD PARAMETERS TIME DIFFERENCE:", (t3-t2).total_seconds(), "seconds...")