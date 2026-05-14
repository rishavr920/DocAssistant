import ollama

response = ollama.list()

# print(response)

# == Chat Example ==

# res = ollama.chat(
#     model="phi3",
#     messages=[
#         {
#             "role": "user",
#             "content": "why is the sky blue?",
#         }
#     ]
# )
# # print(res)
# print(res["message"]["content"])


# ==streaming example===

# res = ollama.chat(
#     model="phi3",
#     messages=[
#         {
#             "role": "user",
#             "content": "why is the sky blue?",
#         }
#     ],
#     stream=True,
# )

# for chunk in res:
#     print(chunk["message"]["content"], end="", flush=True)


# the ollama python library's api is designed around the ollama rest API 


# Generate example

# res = ollama.generate(
#     model="phi3",
#     prompt="why is the sky blue?",
# )

# # show
# print(ollama.show("phi3"))


ollama.create(
    model="knowitall",
    from_="phi3",
    system="You are very smart assistant who knows everything about oceans.",
    parameters={"temperature": 0.1}
)

res = ollama.generate(model="knowitall", prompt="why is the ocean so salty?")

print(res["response"])

# for deleting the model
ollama.delete("knowitall")