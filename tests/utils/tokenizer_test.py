from unittest.mock import patch

import tiktoken

from scrapegraphai.utils import num_tokens_calculus, split_text_into_chunks


def test_special_token_spelling_in_scraped_text() -> None:
    # Use a byte vocabulary to test real tokenization without downloading a model.
    encoding = tiktoken.Encoding(
        name="test",
        pat_str=r".+",
        mergeable_ranks={bytes([i]): i for i in range(256)},
        special_tokens={"<|endoftext|>": 256},
    )
    text = "The tokenizer docs mention “<|endoftext|>”."

    with patch("tiktoken.encoding_for_model", return_value=encoding):
        assert num_tokens_calculus(text) == len(text.encode())
        assert split_text_into_chunks(text, chunk_size=100) == [text]
