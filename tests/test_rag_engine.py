import unittest

from rag_engine import build_context, chunk_text, extractive_answer, retrieve_chunks, tokenize


class TestRagEngine(unittest.TestCase):
    def test_tokenize_removes_common_words(self):
        tokens = tokenize("What is the main problem in NoCap AI?")
        self.assertIn("main", tokens)
        self.assertIn("problem", tokens)
        self.assertIn("nocap", tokens)
        self.assertNotIn("what", tokens)

    def test_chunk_text_returns_chunks(self):
        text = "NoCap AI reduces hallucinations. " * 120
        chunks = chunk_text(text, chunk_words=100, overlap_words=20)
        self.assertGreaterEqual(len(chunks), 2)
        self.assertEqual(chunks[0].index, 1)

    def test_retrieve_relevant_chunk(self):
        text = "Cats like milk. NoCap AI uses Gemini for grounded document answers. Cars use fuel."
        chunks = chunk_text(text, chunk_words=12, overlap_words=2)
        results = retrieve_chunks(chunks, "How does NoCap AI use Gemini?", top_k=1)
        self.assertTrue(results)
        self.assertIn("Gemini", results[0].text)

    def test_extractive_answer_has_source(self):
        text = "NoCap AI reduces hallucinations by grounding answers in uploaded documents."
        chunks = retrieve_chunks(chunk_text(text), "How does it reduce hallucinations?", top_k=1)
        answer = extractive_answer("How does it reduce hallucinations?", chunks)
        self.assertIn("Source", answer)

    def test_build_context_includes_chunk_label(self):
        chunks = retrieve_chunks(chunk_text("NoCap AI is a document assistant."), "document assistant", top_k=1)
        context = build_context(chunks)
        self.assertIn("Chunk", context)


if __name__ == "__main__":
    unittest.main()
