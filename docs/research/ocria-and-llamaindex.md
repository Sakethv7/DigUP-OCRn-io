# OCRia and LlamaIndex applicability

Reviewed: 2026-11-24

## OCRia-1.5

The November 18, 2026 release provides 2B and 4B document-parsing models through LlamaParse. Its improvements target complex tables, charts, forms, bounding boxes, and visual grounding. This can improve the text representation of difficult engineering documents, but it does not search or route among codebases.

Source: https://www.llamaindex.ai/blog/introducing-ocria-1-5

## OCRia-nano through LiteParse

LiteParse is the relevant local candidate. Its optional OCRia-nano package runs on CPU and produces structured Markdown/JSON/text from documents. It should be evaluated only for sources where DigUp's direct indexing loses structure or text.

Source: https://github.com/run-llama/liteparse

## LlamaCloud Index v2

Index v2 provides managed parsing, chunking, embedding, hybrid retrieval, and file-oriented find/grep/read operations. It would introduce a second cloud index and is unnecessary until DigUp's retrieval fails a measured test.

Source: https://developers.llamaindex.ai/llamaparse/cloud-index-v2/getting_started/

