---
name: "Fine-Tuning Guide"
version: "1.0.0"
description: "LoRA, QLoRA, dataset preparation, evaluation, and deployment of fine-tuned models"
tags:
  - fine-tuning
  - lora
  - qlora
  - peft
  - dataset-preparation
  - model-deployment
---

# Fine-Tuning Guide

## Kiedy używać
Aktywuj ten skill gdy:
- Decydujesz czy fine-tuning jest właściwym podejściem (vs RAG, vs prompting)
- Przygotowujesz dataset do fine-tuningu (formatowanie, czyszczenie, walidacja)
- Konfigurujesz LoRA/QLoRA z PEFT (Parameter-Efficient Fine-Tuning)
- Trenujesz fine-tuned model na custom data
- Ewaluujesz jakość fine-tuned modelu vs baseline
- Deployujesz fine-tuned model do produkcji

## Instrukcje

### Kiedy Fine-Tuning (a kiedy nie)
1. Fine-tuning TAK: specyficzny styl/format output, domain-specific terminology, consistent behavior
2. Fine-tuning NIE: factual knowledge (użyj RAG), simple instructions (użyj prompting)
3. Decision tree: prompting → few-shot → RAG → fine-tuning → pre-training (rosnący koszt/effort)
4. Minimum data: 50-100 examples dla format learning, 500-1000 dla domain adaptation
5. Cost-benefit: fine-tuning = upfront cost + cheaper inference; RAG = no upfront + per-query cost
6. Kombinacja: fine-tuned model + RAG = best of both worlds (format + knowledge)

### Dataset Preparation
1. Format: JSONL z `messages` array (OpenAI format) lub `instruction/input/output` (Alpaca format)
2. Quality > quantity: 500 high-quality examples > 5000 noisy examples
3. Diversity: pokryj edge cases, różne długości, różne style — nie tylko happy path
4. Deduplication: usuń duplikaty i near-duplicates (embedding similarity > 0.95)
5. Validation split: 80/10/10 train/val/test — val do early stopping, test do final eval
6. Tokenization check: sprawdź że examples mieszczą się w context window modelu
7. Annotation guidelines: jasne instrukcje dla annotatorów, inter-annotator agreement > 0.8
8. Data augmentation: paraphrasing, back-translation — ostrożnie, nie wprowadzaj noise

### LoRA Configuration
1. LoRA rank (r): 8-64 — wyższy rank = więcej parametrów = lepsze dopasowanie, ale wolniejsze
2. LoRA alpha: zazwyczaj 2x rank (r=16, alpha=32) — skaluje learning rate
3. Target modules: `q_proj, v_proj` (minimum), `q_proj, k_proj, v_proj, o_proj` (lepsze)
4. Dropout: 0.05-0.1 — regularization, zapobiega overfitting na małych datasetach
5. QLoRA: 4-bit quantization (NF4) + LoRA — 4x mniej VRAM, minimalna strata jakości
6. Learning rate: 1e-4 do 5e-5 — niższy niż full fine-tuning
7. Batch size: 4-16 z gradient accumulation — efektywny batch 32-128
8. Epochs: 1-3 dla dużych datasetów, 3-10 dla małych — monitoruj val loss

### Training Process
1. Base model: wybierz odpowiedni rozmiar (7B dla prototypu, 13B-70B dla produkcji)
2. Framework: Hugging Face Transformers + PEFT + TRL (SFTTrainer)
3. Mixed precision: bf16 (Ampere+) lub fp16 — 2x speedup, mniej VRAM
4. Gradient checkpointing: trade compute za memory — pozwala trenować większe modele
5. Monitoring: W&B/MLflow — loguj loss, learning rate, gradient norms
6. Early stopping: monitoruj val loss, patience 2-3 epochs
7. Merge LoRA: po treningu merge adapter z base model dla szybszej inference
8. Reproducibility: zapisz pełną konfigurację, seed, dataset version, base model hash

### Evaluation
1. Automated metrics: perplexity, BLEU/ROUGE (generation), accuracy (classification)
2. Human evaluation: blind comparison fine-tuned vs baseline, Likert scale, A/B testing
3. Task-specific eval: custom eval set z expected outputs, measure exact match / semantic similarity
4. Regression testing: sprawdź że fine-tuning nie pogorszył general capabilities
5. Benchmark suites: MMLU, HellaSwag, HumanEval — porównaj z baseline
6. Overfitting detection: val loss rośnie, train loss spada — stop training, reduce epochs
7. Contamination check: upewnij się że test set nie jest w training data

### Deployment
1. Model format: GGUF (llama.cpp), GPTQ (GPU quantized), AWQ (activation-aware quantized)
2. Serving: vLLM (high throughput), TGI (Hugging Face), Ollama (local), SageMaker (managed)
3. Quantization: 4-bit GPTQ/AWQ dla inference — minimalna strata jakości, 4x mniej VRAM
4. A/B testing: deploy fine-tuned obok baseline, compare metrics na real traffic
5. Rollback: zawsze zachowaj baseline model, automated rollback jeśli metrics degradują
6. Versioning: model card z training config, dataset version, eval results, known limitations

## Przykłady

### QLoRA fine-tuning z PEFT
```python
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from transformers import AutoModelForCausalLM, BitsAndBytesConfig
from trl import SFTTrainer, SFTConfig

# 4-bit quantization config
bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.bfloat16,
)

model = AutoModelForCausalLM.from_pretrained(
    "meta-llama/Llama-3.1-8B", quantization_config=bnb_config
)
model = prepare_model_for_kbit_training(model)

lora_config = LoraConfig(
    r=16, lora_alpha=32, lora_dropout=0.05,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
    task_type="CAUSAL_LM",
)

trainer = SFTTrainer(
    model=model,
    train_dataset=train_dataset,
    eval_dataset=val_dataset,
    peft_config=lora_config,
    args=SFTConfig(
        output_dir="./output",
        num_train_epochs=3,
        per_device_train_batch_size=4,
        gradient_accumulation_steps=8,
        learning_rate=2e-4,
        bf16=True,
        logging_steps=10,
        eval_strategy="steps",
        eval_steps=100,
        save_strategy="steps",
        save_steps=100,
        load_best_model_at_end=True,
    ),
)
trainer.train()
```

### Dataset preparation
```python
import json

def format_for_fine_tuning(examples):
    formatted = []
    for ex in examples:
        formatted.append({
            "messages": [
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": ex["instruction"]},
                {"role": "assistant", "content": ex["output"]},
            ]
        })
    return formatted

# Save as JSONL
with open("train.jsonl", "w") as f:
    for item in format_for_fine_tuning(train_data):
        f.write(json.dumps(item) + "\n")
```

## Anty-wzorce

1. **Fine-tuning zamiast RAG**: trenowanie na factual knowledge — fix: RAG dla knowledge, fine-tuning dla behavior
2. **Za mało danych**: <50 examples → overfitting — fix: minimum 100-500 quality examples
3. **Brak validation set**: nie wiesz kiedy model overfituje — fix: 10-20% data na validation
4. **Za wysoki learning rate**: catastrophic forgetting — fix: 1e-4 do 5e-5, warmup steps
5. **Brak baseline comparison**: nie wiesz czy fine-tuning pomógł — fix: eval baseline vs fine-tuned
6. **Full fine-tuning na consumer GPU**: OOM — fix: QLoRA, gradient checkpointing
7. **Ignorowanie data quality**: garbage in, garbage out — fix: manual review, annotation guidelines
8. **Brak model card**: deploy bez dokumentacji — fix: training config, eval results, limitations
