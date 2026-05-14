import ollama
import os

model="phi3"

# paths to input and output files

input_file = "./data/grocery_list.txt"
output_file = "./data/categorized_grocery_list.txt"

# check if the input file exits

if not os.path.exists(input_file):
    print(f"Input file '{input_file}' not found.")
    exit(1)

# read the uncategorized grocery items from the input file
with open(input_file,"r") as f:
    items = f.read().strip()


# prepare the prompt for the model

prompt = f"""
You are an assistant that categorizes and sorts grocery items.f

Here is a list of grocery items: 

{items}

Please: 

1. Categorize these items into appropiate categories such as Produce, Diary, Meat, Bakery, Beverages etc.
2. Sort the items alphabetically within each category.
3. Present the categorized list in a clear and organized manner, using bullet points or numbering.

"""

# send the prompt and get the response

try:
    response = ollama.generate(model=model, prompt=prompt)
    generated_text = response.get("response","")
    print("=========Categorized List==========")
    print(generated_text)

    # write the categorized list to the output file
    with open(output_file,"w") as f:
        f.write(generated_text.strip())

    print(f"categorized grocery list has been saved to '{output_file}'")

except Exception as e:
    print("An error occurred:",str(e))