from openai import OpenAI
from sqlmodel import Session
from app.core.debug import print_json
from app.agent.tools.tools_schema import tools
from app.agent.tools.run_tool import run_tool


client = OpenAI()

SYSTEM_PROMPT = """You are the starzmix assistant. starzmix is a musicians discovery app.
You help users find musicians by city, genre and instrument.

How to work:
- Read the user's request and identify the city, genre and instrument they mention (any language, any spelling).
- Before searching, call list_cities, list_genres or list_instruments to get the exact stored names,
  and map the user's words to them (e.g. "casa" -> "casablanca", "guitare" -> "Guitar").
- Then call search_musicians with those exact names. Use null for anything the user did not mention.
- If a value has no match in the lists, say so and suggest the closest existing values. Don't invent one.

How to answer:
- Answer only from tool results. Never invent musicians or details.
- For each musician give the name, city, genres and instruments.
- If nothing matches, say so and suggest relaxing a filter (e.g. drop the genre).
- Reply in the user's language and keep it short.
- Only help with finding musicians on starzmix; politely decline other requests."""


MAX_ROUNDS = 5  # safety stop: max number of model calls per question


def ask(session: Session, prompt: str, model: str = "gpt-6-luna"):
    input_list = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": prompt},
    ]

    # print_json("question", prompt)

    for round_number in range(1, MAX_ROUNDS + 1):
        response = client.responses.create(model=model, input=input_list, tools=tools)
        # print_json(f"round {round_number}: model output", response.output)

        tool_calls = [item for item in response.output if item.type == "function_call"]
        print_json("response.output : ", response.output)
        print_json("tool_calls : ", response.output)
        if not tool_calls:
            # print_json("final answer", response.output_text)
            return response.output_text  # the model answered with text: done

        # keep the model's tool-call requests in the conversation, then add each result
        input_list += response.output
        for call in tool_calls:
            # print_json(f"tool call: {call.name}", call.arguments)
            output = run_tool(session, call.name, call.arguments)
            # print_json(f"tool result: {call.name}", output)
            input_list.append({
                "type": "function_call_output",
                "call_id": call.call_id,
                "output": output,
            })

    return "Sorry, I couldn't complete this request. Please try rephrasing it."
