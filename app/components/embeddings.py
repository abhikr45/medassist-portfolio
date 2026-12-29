import numpy as np
import onnxruntime as ort
from huggingface_hub import hf_hub_download
from langchain_core.embeddings import Embeddings
from tokenizers import Tokenizer

MODEL = "sentence-transformers/all-MiniLM-L6-v2"
REVISION = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"


def model_file(name):
    return hf_hub_download(MODEL, name, revision=REVISION, token=False)


class MiniLMEmbeddings(Embeddings):
    def __init__(self):
        self.tokenizer = Tokenizer.from_file(model_file("tokenizer.json"))
        self.tokenizer.enable_truncation(max_length=256)
        options = ort.SessionOptions()
        options.intra_op_num_threads = 1
        options.inter_op_num_threads = 1
        options.enable_cpu_mem_arena = False
        self.model = ort.InferenceSession(
            model_file("onnx/model_quint8_avx2.onnx"),
            sess_options=options,
            providers=["CPUExecutionProvider"],
        )

    def embed_query(self, text):
        tokens = self.tokenizer.encode(text.strip())
        inputs = {
            "input_ids": np.array([tokens.ids], dtype=np.int64),
            "attention_mask": np.array([tokens.attention_mask], dtype=np.int64),
            "token_type_ids": np.array([tokens.type_ids], dtype=np.int64),
        }
        hidden = self.model.run(None, inputs)[0]
        # Match MiniLM's mean pooling and normalization for the existing FAISS index.
        vector = hidden[0, inputs["attention_mask"][0] == 1].mean(axis=0)
        return (vector / max(np.linalg.norm(vector), 1e-12)).tolist()

    def embed_documents(self, texts):
        return [self.embed_query(text) for text in texts]


def get_embedding_model():
    return MiniLMEmbeddings()
