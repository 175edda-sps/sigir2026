The UQV generation tooling is located inside the SIGIR-23-SRP-UQV100-GPT-Query-Variants
directory; this is cloned directly from https://github.com/MarwahAlaofi/SIGIR-23-SRP-UQV100-GPT-Query-Variants/

Some modifications are made:

1. In the original work, a single randomly sampled backstory with all UQVs was
used for constructing the instruction prompt. However, we don't need to just use
a single sample, as we are not generating queries for the same target collection.
Instead, there is an argument that asks how many examples to provide.

2. In the original work, the prompt format retained the input order of the
example UQVs. However, I have opted to randomly shuffle them to avoid any
ordering effects/pattern matching from the LLM.

3. I have also provided an argument to limit the number of example queries to
generate for each example.

-----

Example execution:


```
cd SIGIR-23-SRP-UQV100-GPT-Query-Variants/variant_generation

# temp = 0
# 5 examples
# each example has 20 queries
python3.11 generate_variants.py 0 USR_OURS 5 20


------

I have generated 4 sets of UQVs:

- 5 Examples with 20 queries per example
- Temp = 0 OR 0.5
- Model = gpt-3.5-turbo OR gpt-4o



