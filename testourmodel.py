from mlx_lm import load, generate

# 1. Base model you originally fine-tuned
BASE_MODEL = "/Users/rpandey/DevHub/OlfactaIQ/model/qwne2_3B"

# 2. Your trained LoRA adapter
ADAPTER_PATH = "/Users/rpandey/DevHub/OlfactaIQ/model/olfactaiq-lora/"

# Load model + tokenizer with adapter
model, tokenizer = load(
    BASE_MODEL,
    adapter_path=ADAPTER_PATH,   # name may be adapter_file/adapter_path in your script
)

def ask_olfactaiq(prompt: str):
    full_prompt = f"""You are OlfactaIQ, a fragrance expert.
Answer briefly and concretely.

{prompt}
"""
    out = generate(
        model,
        tokenizer,
        prompt=full_prompt,
        max_tokens=256,
    )
    print(out)

# Example test
ask_olfactaiq(
    "User profile: oily skin, very cold and dry climate, hates sweet gourmands, prefers fresh woods.\n"
    "Recommend 3 perfumes from our catalog and explain why each fits."
)
