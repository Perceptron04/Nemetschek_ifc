import os
import json
from pathlib import Path
import torch
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    TrainingArguments,
    Trainer,
    DataCollatorForLanguageModeling
)
from peft import get_peft_model, LoraConfig, TaskType
from torch.utils.data import Dataset

class IFCRepairDataset(Dataset):
    def __init__(self, data_dir, tokenizer, max_length=1024):
        self.pairs = []
        self.tokenizer = tokenizer
        self.max_length = max_length

        label_dir = os.path.join(data_dir, "fault_labels")
        for label_file in os.listdir(label_dir):
            with open(os.path.join(label_dir, label_file)) as f:
                meta = json.load(f)

            corrupted_path = meta["corrupted_file"]
            clean_path = meta["clean_file"]

            if not os.path.exists(corrupted_path) or not os.path.exists(clean_path):
                continue

            with open(corrupted_path, "r", errors="ignore") as f:
                corrupted_text = "\n".join(f.readlines()[:500])

            with open(clean_path, "r", errors="ignore") as f:
                clean_text = "\n".join(f.readlines()[:500])

            prompt = f"### Corrupted IFC:\n{corrupted_text}\n\n### Repaired IFC:\n{clean_text}"
            self.pairs.append(prompt)

        print(f"Loaded {len(self.pairs)} training pairs")

    def __len__(self):
        return len(self.pairs)

    def __getitem__(self, idx):
        enc = self.tokenizer(
            self.pairs[idx],
            max_length=self.max_length,
            padding="max_length",
            truncation=True,
            return_tensors="pt"
        )
        input_ids = enc["input_ids"].squeeze()
        attention_mask = enc["attention_mask"].squeeze()
        return {
            "input_ids": input_ids,
            "attention_mask": attention_mask,
            "labels": input_ids.clone()
        }


# ── Model Setup ──
print("Loading Qwen2.5-3B-Instruct... (~4GB download, wait karo)")
model_name = "Qwen/Qwen2.5-3B-Instruct"

tokenizer = AutoTokenizer.from_pretrained(
    model_name,
    trust_remote_code=True
)
tokenizer.pad_token = tokenizer.eos_token

base_model = AutoModelForCausalLM.from_pretrained(
    model_name,
    dtype=torch.float16,
    device_map="auto"
)

# LoRA config
lora_config = LoraConfig(
    task_type=TaskType.CAUSAL_LM,
    r=16,
    lora_alpha=32,
    lora_dropout=0.05,
    target_modules=["q_proj", "v_proj", "k_proj", "o_proj"]
)
model = get_peft_model(base_model, lora_config)
model.print_trainable_parameters()

# ── Dataset ──
dataset = IFCRepairDataset("dataset", tokenizer, max_length=1024)

train_size = int(0.9 * len(dataset))
val_size = len(dataset) - train_size
train_dataset, val_dataset = torch.utils.data.random_split(
    dataset, [train_size, val_size]
)
print(f"Train: {len(train_dataset)}, Val: {len(val_dataset)}")

output_dir = Path("model_output").resolve()
final_dir = output_dir / "final"
output_dir.mkdir(parents=True, exist_ok=True)
print(f"Training outputs directory: {output_dir}")
print("Checkpoints will be saved as: model_output/checkpoint-<step>")

# ── Training Args ──
training_args = TrainingArguments(
    output_dir=str(output_dir),
    num_train_epochs=3,
    per_device_train_batch_size=1,
    per_device_eval_batch_size=1,
    gradient_accumulation_steps=8,
    warmup_steps=10,
    weight_decay=0.01,
    logging_steps=5,
    eval_strategy="epoch",
    save_strategy="epoch",
    load_best_model_at_end=True,
    fp16=True,
    report_to="none",
    dataloader_pin_memory=False,
    optim="adamw_torch"
)

# ── Trainer ──
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=val_dataset,
    data_collator=DataCollatorForLanguageModeling(tokenizer, mlm=False)
)

print("Starting training...")
train_result = trainer.train()

checkpoint_dirs = sorted(output_dir.glob("checkpoint-*"))
if checkpoint_dirs:
    print("Saved checkpoints:")
    for checkpoint in checkpoint_dirs:
        print(f"- {checkpoint}")
else:
    print("No checkpoint directory found yet.")

model.save_pretrained(str(final_dir))
tokenizer.save_pretrained(str(final_dir))
print(f"Final model saved to: {final_dir}")
print(f"Train metrics: {train_result.metrics}")
