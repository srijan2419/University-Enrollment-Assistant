"""Frozen FLAN-T5 encoder and constrained decoder using CPU ONNX Runtime."""
import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer
from tools.fetch_models import ASSETS, WEIGHTS, digest
from pathlib import Path

class Model:
    def __init__(self):
        for remote, wanted in ASSETS.items():
            p = WEIGHTS / Path(remote).name
            if digest(p) != wanted:
                raise ValueError(f"Model integrity check failed for {p.name}")
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = 1
        opts.inter_op_num_threads = 1
        self.tokenizer = Tokenizer.from_file(str(WEIGHTS / "tokenizer.json"))
        self.tokenizer.enable_truncation(max_length=256)
        def session(name):
            return ort.InferenceSession(str(WEIGHTS / f"{name}_model_quantized.onnx"),
                sess_options=opts, providers=["CPUExecutionProvider"])
        self.encoder, self.decoder = session("encoder"), session("decoder")

    def encode(self, text):
        ids = np.array([self.tokenizer.encode(text).ids], dtype=np.int64)
        mask = np.ones_like(ids)
        hidden, = self.encoder.run(None, {"input_ids": ids, "attention_mask": mask})
        return hidden, mask

    def vector(self, text):
        hidden, _ = self.encode(text)
        v = hidden[0].mean(axis=0)
        return v / max(np.linalg.norm(v), 1e-12)

    def choose_wording(self, question, row):
        # Score both entire permitted sequences under the pretrained decoder.
        # Left shift the target with T5's start token (pad=0). Ignore padded targets.
        prompt = f"Answer the question using this policy. Policy: {row['answers'][0]} Question: {question}"
        hidden, mask = self.encode(prompt)
        seqs = [self.tokenizer.encode(a).ids for a in row["answers"]]
        longest = max(map(len, seqs))
        inputs = np.zeros((len(seqs), longest), dtype=np.int64)
        for i, seq in enumerate(seqs):
            inputs[i, 1:len(seq)] = seq[:-1]
        logits, = self.decoder.run(["logits"], {
            "input_ids": inputs, "encoder_attention_mask": np.repeat(mask, len(seqs), axis=0),
            "encoder_hidden_states": np.repeat(hidden, len(seqs), axis=0)})
        scores = []
        for i, seq in enumerate(seqs):
            z = logits[i, :len(seq)]
            norm = np.logaddexp.reduce(z, axis=1)
            scores.append(float((z[np.arange(len(seq)), seq] - norm).mean()))
        return row["answers"][int(np.argmax(scores))]
