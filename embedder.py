import numpy as np

from config import (
    EMBEDDING_MODEL,
    MAX_SEQ_LENGTH,
    MODEL_CACHE_DIR
)

# --------------------------------------------------
# MINILM EMBEDDER
# --------------------------------------------------

class MiniLMEmbedder:

    def __init__(
        self,
        model_name=EMBEDDING_MODEL,
        max_length=MAX_SEQ_LENGTH
    ):

        import onnxruntime as ort
        from huggingface_hub import hf_hub_download
        from tokenizers import Tokenizer

        print("Loading MiniLM model...")

        # Download once; reuse the local cache afterwards.
        model_path = hf_hub_download(
            repo_id=model_name,
            filename="onnx/model.onnx",
            cache_dir=str(MODEL_CACHE_DIR)
        )

        tokenizer_path = hf_hub_download(
            repo_id=model_name,
            filename="tokenizer.json",
            cache_dir=str(MODEL_CACHE_DIR)
        )

        self.tokenizer = Tokenizer.from_file(tokenizer_path)

        self.tokenizer.enable_truncation(
            max_length=max_length
        )

        self.tokenizer.enable_padding(
            pad_id=0,
            pad_token="[PAD]"
        )

        options = ort.SessionOptions()
        options.log_severity_level = 3

        self.session = ort.InferenceSession(
            model_path,
            sess_options=options,
            providers=["CPUExecutionProvider"]
        )

        self.input_names = {
            item.name
            for item in self.session.get_inputs()
        }

        print("MiniLM model loaded successfully.")

    def _encode_batch(self, texts):

        encodings = self.tokenizer.encode_batch(texts)

        input_ids = np.array(
            [e.ids for e in encodings],
            dtype=np.int64
        )

        attention_mask = np.array(
            [e.attention_mask for e in encodings],
            dtype=np.int64
        )

        feeds = {
            "input_ids": input_ids,
            "attention_mask": attention_mask
        }

        if "token_type_ids" in self.input_names:
            feeds["token_type_ids"] = np.array(
                [e.type_ids for e in encodings],
                dtype=np.int64
            )

        token_embeddings = self.session.run(
            None,
            feeds
        )[0]

        mask = attention_mask[:, :, None].astype(np.float32)

        summed = (token_embeddings * mask).sum(axis=1)

        counts = np.clip(
            mask.sum(axis=1),
            1e-9,
            None
        )

        return summed / counts

    def encode(
        self,
        texts,
        batch_size=32,
        normalize_embeddings=True,
        show_progress_bar=False,
        **_ignored
    ):

        single = isinstance(texts, str)

        if single:
            texts = [texts]

        batches = range(
            0,
            len(texts),
            batch_size
        )

        if show_progress_bar:
            try:
                from tqdm import tqdm
                batches = tqdm(batches, desc="Batches")
            except ImportError:
                pass

        vectors = [
            self._encode_batch(
                list(texts[start:start + batch_size])
            )
            for start in batches
        ]

        embeddings = np.vstack(vectors).astype(np.float32)

        if normalize_embeddings:
            norms = np.linalg.norm(
                embeddings,
                axis=1,
                keepdims=True
            )

            embeddings = embeddings / np.clip(
                norms,
                1e-12,
                None
            )

        return embeddings[0] if single else embeddings
