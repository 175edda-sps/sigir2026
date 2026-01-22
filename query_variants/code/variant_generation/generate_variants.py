import pandas as pd
import sys
from GPT3Completion import *
from DataManager import *
import os
from dotenv import load_dotenv
from tqdm import tqdm
import prompts

def main():
    # Check if the number of arguments is correct
    if len(sys.argv) != 5:
        print("Usage: python generate_variants.py temp promptstyle example_count queries_per_example")
        sys.exit(1)

    # Read the command line parameters
    temp = float(sys.argv[1])
    promptstyle = sys.argv[2]
    example_count = int(sys.argv[3])
    queries_per_example = int(sys.argv[4])

    load_dotenv("api.env")
    api_key = os.environ.get('OPENAI_API_KEY')
    # load bs and variants using the DataManager class
    dm = DataManager("data/uqv100-backstories.tsv", "data/uqv100-systemInputRun-uniqueOnly-spelledNormQueries.tsv",
                     "podcastdata/trec-descriptions.tsv", # JMM: We read our own data too
                     data_src="PodcastQVs")

    bs = dm.our_bs_data["Backstory"].tolist()

    # generate a random example to be added to the prompt

    examples = dm.generate_random_examples(example_count, queries_per_example)
    # generate the inputs to the model
    prompt_ls = dm.generate_prompts(examples, promptstyle)

    print("# of prompts to be submitted: {}".format(len(prompt_ls)))
    #for i in prompt_ls:
    #     print(i)
    print(" ========================= ")
    print("Do you want to continue(y/n)?")
    ans = input()
    if ans == "n":
        exit()

    generated_variants = []
    uqv_ids = []
    bs_ls = []
    
    # Configure openai
    client = openai.OpenAI(api_key=api_key)
    #MODEL = "gpt-3.5-turbo"
    MODEL = "gpt-4o"
    MAX_TOK = 3000

    print("DEBUG: Global settings ----")
    print("DEBUG: Model =", MODEL)
    print("DEBUG: Temperature =", temp)
    print("DEBUG: Maximum tokens =", MAX_TOK)

    try:
        for i in tqdm(range(0,len(prompt_ls))):
            #print(example)
            #print("J: PROMPT IS = ", prompt_ls[i])
            #print("ENDPROMPT")
            print("DEBUG: Prompt Info ----")
            print("DEBUG: START System Prompt")
            print(prompts.SYS_OURS)
            print("DEBUG: END System Prompt")
            print("DEBUG: START User Prompt")
            print(prompt_ls[i])
            print("DEBUG: END User Prompt")


            response = client.chat.completions.create(
                model=MODEL,
                messages=[  {
                            "role" : "system",
                            "content": prompts.SYS_OURS
                            },
                            { 
                            "role":"user", 
                            "content": prompt_ls[i], 
                            } 
                          ],
                temperature=temp,
                max_tokens=MAX_TOK,
            )
            #print(response)
            response = response.choices[0].message.content.strip()
            for ln in response.split("\n"):
                generated_variants.append(ln)
                uqv_ids.append("ATV100." + str(i + 1).zfill(3))
                bs_ls.append(bs[i])
    except Exception as e:
        print("Error connecting to openai.. " + str(e))
    finally:
        generated_data = pd.DataFrame({"ATV100Id": uqv_ids, "backstory": bs_ls,"query": generated_variants})
        generated_data.to_csv(dm.data_src + "_GPT_variants_temp_" + str(temp))

if __name__ == "__main__":
    main()
