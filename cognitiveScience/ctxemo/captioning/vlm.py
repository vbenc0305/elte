"""Hugging Face VLM wrapper (needs `pip install -e .[ml]` and a GPU; run on Colab).

NOT exercised by the unit tests (no torch / GPU on the development machine): it was written against the
documented transformers API for Qwen2-VL and must be smoke-tested on Colab with `--limit 3` before the
pilot. Other VLMs (LLaVA, BLIP-2 ...) can be tried by passing any object with the same `caption` method
to `run_captioning`.
"""

from __future__ import annotations

import numpy as np

from ctxemo.captioning.prompt import GENERATION


class QwenVLCaptioner:
    def __init__(self, model_id: str = "Qwen/Qwen2-VL-2B-Instruct"):
        import torch
        from transformers import AutoProcessor, Qwen2VLForConditionalGeneration

        if not torch.cuda.is_available():
            raise RuntimeError("No CUDA GPU: in Colab use Runtime -> Change runtime type -> T4 GPU, then restart.")
        self.model_id = model_id
        self.processor = AutoProcessor.from_pretrained(model_id)
        self.model = Qwen2VLForConditionalGeneration.from_pretrained(
            model_id, torch_dtype=torch.float16, device_map="auto"
        )

    def caption(self, image_rgb: np.ndarray, prompt: str) -> str:
        from PIL import Image

        im = Image.fromarray(image_rgb)
        scale = GENERATION["max_side_px"] / max(im.size)
        if scale < 1:
            im = im.resize((round(im.width * scale), round(im.height * scale)))
        messages = [{"role": "user", "content": [{"type": "image"}, {"type": "text", "text": prompt}]}]
        text = self.processor.apply_chat_template(messages, add_generation_prompt=True)
        inputs = self.processor(text=[text], images=[im], return_tensors="pt").to(self.model.device)
        out = self.model.generate(**inputs, max_new_tokens=GENERATION["max_new_tokens"], do_sample=GENERATION["do_sample"])
        new_tokens = out[:, inputs["input_ids"].shape[1]:]
        return self.processor.batch_decode(new_tokens, skip_special_tokens=True)[0].strip()
