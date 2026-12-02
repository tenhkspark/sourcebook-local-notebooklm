# Summary length: short

Notebook: `nb_2fe21d4538`

Question: Summarize the main disagreement between long-context LLMs and RAG in this corpus. Give the two camps, cite the exact sentences, and do not use outside knowledge.

Citations: 9

Usage: `{"input_tokens": 975946, "output_tokens": 3758, "total_tokens": 979704, "cache_read_tokens": 0, "cache_write_tokens": 0}`

---

The corpus frames the main disagreement as whether long-context LLMs make RAG redundant, or whether RAG remains necessary/advantageous.

**Camp 1 — long-context LLMs can match or beat RAG**
- “Results reveal that when resourced sufficiently, LC consistently outperforms RAG in terms of average performance.” [[c:s_171344aef3:0]]
- “At the 128k token level, the largest size comparable across all models, LCLMs rival the performance of Gecko [31], a leading textual retrieval system.” [[c:s_82b3f9beca:3]]
- “It is evident that the inclusion of RAG does not enhance the model’s overall performance on the Loong, and there is a noticeable decline in assessment.” [[c:s_b8906281de:10]]
- “In addition, these experiments also confirm that the questions in LongBench v2 are challenging and cannot be solved solely through retrieval.” [[c:s_759f22e0ff:11]]

**Camp 2 — RAG remains necessary or advantageous**
- “However, RAG’s significantly lower cost remains a distinct advantage.” [[c:s_171344aef3:0]]
- “While LC demonstrate superior performance in long-context understanding, RAG remains a viable option due to its lower cost and advantages when the input considerably exceeds the model’s context window size.” [[c:s_171344aef3:9]]
- “This finding highlights the effectiveness of RAG when the input text considerably exceeds the model’s context window size, emphasizing a specific use case of RAG.” [[c:s_171344aef3:3]]
- “However, for ultra-long context sets, a high top-k setting of RAG can produce certain effects.” [[c:s_b8906281de:10]]
- “However, our proposed multi-step retrieval pipeline significantly improves accuracy to 0.66 (>50% improvement).” [[c:s_42a0cc5239:0]]

A recurring conditional in the corpus is scale: “While LCLMs’s performance does degrade when scaling the corpus to millions of tokens (Figure 5), the parity at 128k still suggests the potential of LCLMs to be used for retrieval tasks.” [[c:s_82b3f9beca:7]] “Figure 5 reveals that while LCLMs match RAG performance at 128k compared to a pipeline, performance drops at 1M corresponding to the drop found in LCLM text retrieval performance.” [[c:s_82b3f9beca:8]]
