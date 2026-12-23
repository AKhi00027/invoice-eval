"""Run a small open model on CPU. Only invoice text is passed to the tokenizer."""

import json
import os
from pathlib import Path

MODEL = "google/flan-t5-small"
REVISION = "0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab"
ROOT = Path(__file__).resolve().parent
PROMPTS = {
    "direct": "What is the amount due now in rupees? Give just the number.\nInvoice: {text}\nAnswer:",
    "explicit": (
        "Read this invoice. Extract only the balance explicitly payable now. "
        "Return one number in rupees. If the amount due now is missing, return UNKNOWN. "
        "Do not calculate.\nInvoice: {text}\nBalance due now:"
    ),
}


def predict(cases, generate):
    return {
        name: [{"id": row["id"], "answer": generate(template.format(text=row["text"]))}
               for row in cases]
        for name, template in PROMPTS.items()
    }


def main():
    import torch
    import transformers
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

    torch.set_num_threads(2)
    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=REVISION, trust_remote_code=False)
    model = AutoModelForSeq2SeqLM.from_pretrained(
        MODEL, revision=REVISION, use_safetensors=True, trust_remote_code=False
    ).eval()

    @torch.inference_mode()
    def generate(prompt):
        inputs = tokenizer(prompt, return_tensors="pt")
        output = model.generate(**inputs, do_sample=False, num_beams=1, max_new_tokens=24)
        return tokenizer.decode(output[0], skip_special_tokens=True)

    cases = json.loads((ROOT / "cases.json").read_text(encoding="utf-8"))
    data = {"model": MODEL, "revision": REVISION, "transformers": transformers.__version__,
            "torch": torch.__version__, "run_id": os.environ.get("GITHUB_RUN_ID"),
            "commit": os.environ.get("GITHUB_SHA"), "prompts": PROMPTS,
            "predictions": predict(cases, generate)}
    (ROOT / "fresh.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    if os.environ.get("GITHUB_ACTIONS") == "true":
        # Public synthetic benchmark only. Preserve the raw run in the build log.
        print("BENCHMARK_JSON " + json.dumps(data))
    print("Saved fresh.json")


if __name__ == "__main__":
    main()
