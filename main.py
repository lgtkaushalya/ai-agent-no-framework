#main.py
from dotenv import load_dotenv
import os

# Load environment variables (e.g., OPENAI_API_KEY) before importing Agent
load_dotenv()

from agent import Agent

prompt = """
You run in a loop of Thought, Action, PAUSE, Observation.
At the end of the loop you output an Answer
Use Thought to describe your thoughts about the question you have been asked.
Use Action to run one of the actions available to you - then return PAUSE.
Observation will be the result of running those actions.

Your available actions are:

calculate:
e.g. calculate: 4 * 7 / 3
Runs a calculation and returns the number - uses Python so be sure to use floating point syntax if necessary

average_dog_weight:
e.g. average_dog_weight: Collie
returns average weight of a dog when given the breed

Example session:

Question: How much does a Bulldog weigh?
Thought: I should look the dogs weight using average_dog_weight
Action: average_dog_weight: Bulldog
PAUSE

You will be called again with this:

Observation: A Bulldog weights 51 lbs

You then output:

Answer: A bulldog weights 51 lbs
""".strip()

def calculate(what):
    return eval(what)

def average_dog_weight(name):
    if name in "Scottish Terrier": 
        return("Scottish Terriers average 20 lbs")
    elif name in "Border Collie":
        return("a Border Collies average weight is 37 lbs")
    elif name in "Toy Poodle":
        return("a toy poodles average weight is 7 lbs")
    else:
        return("An average dog weights 50 lbs")

known_actions = {
    "calculate": calculate,
    "average_dog_weight": average_dog_weight
}

def parse_action(text: str):
    for line in text.splitlines():
        if line.strip().lower().startswith("action:"):
            try:
                _, rest = line.split(":", 1)
                name, arg = rest.strip().split(":", 1)
                return name.strip(), arg.strip()
            except ValueError:
                return None
    return None

def debug_print(text: str) -> None:
    if os.getenv("DEBUG_AGENT"):
        print(text)

def run(question: str) -> str:
    agent = Agent(prompt)
    response = agent(question)
    debug_print(response)

    max_loops = 5
    for _ in range(max_loops):
        for line in response.splitlines():
            if line.strip().lower().startswith("answer:"):
                return line.split(":", 1)[1].strip()
            
        parsed = parse_action(response)
        if not parsed:
            return response

        action_name, action_input = parsed
        action = known_actions.get(action_name)
        if not action:
            observation = f"Unknown action: {action_name}"
        else:
            try:
                observation = str(action(action_input))
            except Exception as exc:
                observation = f"Action error: {exc}"

        obs_msg = f"Observation: {observation}"
        debug_print(obs_msg)
        response = agent(obs_msg)
        debug_print(response)

def main():    
    result = run("How much is the sum of a toy poodle and a Scottish Terrier weigh?")
    print(result)

if __name__ == "__main__":
    main()