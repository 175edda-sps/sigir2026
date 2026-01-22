import pandas as pd
import random
import prompts

# load and prepare backstories/description given a data source. It is primarly used for the UQV100 but can be easily adapted to suite other data formats

class DataManager:

    # JMM: Added "gen_path" that contains a file formatted the same way as the
    # one provided in "var_path" but contains the data we wish to generated
    # QVs for -- The bs_ and var_path will still refer to UQV100 data for
    # in-context learning examples
    def __init__(self, bs_path, var_path, gen_path, data_src):
        self.data_src = data_src
        if self.data_src == "UQV":
            self.bs_id_col = "UQV100Id"
            self.bs_col= "Backstory"
            self.var_col= "variant"
        else: # used for other data sources -> JMM: Modified for podcast data
            self.bs_id_col = "UQV100Id"
            self.our_bs_id_col = "QVID"
            self.bs_col = "Backstory"
            self.var_col = "variant"
        self.bs_data = pd.read_csv(bs_path,sep="\t") # UQV100 Backstories
        self.our_bs_data = pd.read_csv(gen_path,sep="\t") # Our backstories
        self.var_data = pd.read_csv(var_path,sep="\t",names=[self.bs_id_col,self.var_col]) # Our data


    def generate_prompts(self, examples, prompt_type):
        prompt_ls = []
        if prompt_type == "DESC_A":
            instruction = prompts.DESC_A
        elif prompt_type == "DESC_B":
            instruction = prompts.DESC_B
        elif prompt_type == "DESC_C":
            instruction = prompts.DESC_C
        elif prompt_type == "DESC_def":
            instruction = prompts.DESC_def
        elif prompt_type == "USR_OURS":
            instruction = prompts.USR_OURS
        else:
            print("Error: prompt_style not found...")
            exit(0)

        # JMM: Use our backstories, not the UQV ones
        bs_ls = self.our_bs_data[self.bs_col].tolist()

        for bs in bs_ls:
            # Firstly, supply our user prompt
            prompt = instruction + "\n\n"
            # Then supply the examples
            for ex in examples:
              prompt += "Backstory: " + ex + "\n\n"
            
            prompt += "Backstory: " + bs + " => "
            prompt_ls.append(prompt)
        return prompt_ls

    def generate_random_examples(self, num_examples = 1, num_queries = 1000000):
        examples = []
        assert num_examples <= 10, "We limit examples to 10 for now..."
        random.seed(2025)
        bs_id_ls = self.bs_data[self.bs_id_col].tolist()
        random_pos = random.sample(range(1, len(bs_id_ls)), num_examples)
        
        for idx in random_pos:
            random_id = bs_id_ls[idx]
            # get the bs
            bs = self.bs_data[self.bs_data[self.bs_id_col] == random_id][self.bs_col].iloc[0]
            # get variants
            variants = self.var_data[self.var_data[self.bs_id_col].apply(return_topic_id) == random_id][self.var_col].tolist()
            random.shuffle(variants) # ensure no bias due to lexi-order
            variants_st = "\n".join(variants[0:num_queries]) # JMM: Limit the number of examples provided, and we shuffle them...
            example = bs + " => \n" + variants_st
            examples.append(example)
        return examples

def return_topic_id(id):
    id_parts = str(id).split("|")
    return str(id_parts[2])
