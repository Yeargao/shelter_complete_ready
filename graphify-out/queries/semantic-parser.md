# semantic-parser

Source SHA: `2e70a6fd1383fe923070b869433e510342f409a9`

Matched 57 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- care_dialogue.py — `backend/care_dialogue.py:L1`
- care_dialogue_cases.py — `backend/care_dialogue_cases.py:L1`
- chat_intent.py — `backend/chat_intent.py:L1`
- chat_semantic.py — `backend/chat_semantic.py:L1`
- SemanticSelection — `backend/chat_semantic.py:L126`
- Held-out authored conversations; not imported by runtime intent recognition.… — `backend/care_dialogue_cases.py:L1`
- choices() — `backend/care_dialogue.py:L45`
- matching_labels() — `backend/care_dialogue.py:L37`
- model_choice() — `backend/care_dialogue.py:L83`
- next_text() — `backend/care_dialogue.py:L92`
- Local-first care intent routing. The model may classify, never select a task or… — `backend/care_dialogue.py:L1`
- Return all plausible (task label, outcome) pairs; never choose by list order. — `backend/care_dialogue.py:L46`
- SemanticClassification — `backend/care_dialogue.py:L63`
- validate_classification() — `backend/care_dialogue.py:L69`
- agent_mode() — `backend/chat_intent.py:L263`
- blocked() — `backend/chat_intent.py:L163`
- dates() — `backend/chat_intent.py:L91`
- decode_context() — `backend/chat_intent.py:L233`
- encode_context() — `backend/chat_intent.py:L227`
- followup() — `backend/chat_intent.py:L224`
- has() — `backend/chat_intent.py:L78`
- injection() — `backend/chat_intent.py:L267`
- local_intent() — `backend/chat_intent.py:L166`
- match_named_entities() — `backend/chat_intent.py:L66`
- matches_name() — `backend/chat_intent.py:L68`
- non_assertive_compound() — `backend/chat_intent.py:L253`
- normalize() — `backend/chat_intent.py:L63`
- number() — `backend/chat_intent.py:L81`
- operation_event() — `backend/chat_intent.py:L289`
- operation_intent() — `backend/chat_intent.py:L293`
- OperationEvent — `backend/chat_intent.py:L278`
- .may_use_read_model() — `backend/chat_intent.py:L285`
- Read-only chat intent parsing, dates and authenticated conversation state. — `backend/chat_intent.py:L1`
- High precision local routing; unknown queries may use the model. — `backend/chat_intent.py:L167`
- Do not split a conditional/uncertain preamble into write-capable clauses. — `backend/chat_intent.py:L254`

## Edges
- care_dialogue.py → choices() (contains; EXTRACTED)
- care_dialogue.py → matching_labels() (contains; EXTRACTED)
- care_dialogue.py → model_choice() (contains; EXTRACTED)
- care_dialogue.py → next_text() (contains; EXTRACTED)
- care_dialogue.py → SemanticClassification (contains; EXTRACTED)
- care_dialogue.py → validate_classification() (contains; EXTRACTED)
- care_dialogue.py → agent_mode() (imports; EXTRACTED)
- Held-out authored conversations; not imported by runtime intent recognition.… → care_dialogue_cases.py (rationale_for; EXTRACTED)
- model_choice() → validate_classification() (calls; EXTRACTED)
- model_choice() → agent_mode() (calls; EXTRACTED)
- Local-first care intent routing. The model may classify, never select a task or… → care_dialogue.py (rationale_for; EXTRACTED)
- Return all plausible (task label, outcome) pairs; never choose by list order. → choices() (rationale_for; EXTRACTED)
- chat_intent.py → agent_mode() (contains; EXTRACTED)
- chat_intent.py → blocked() (contains; EXTRACTED)
- chat_intent.py → dates() (contains; EXTRACTED)
- chat_intent.py → decode_context() (contains; EXTRACTED)
- chat_intent.py → encode_context() (contains; EXTRACTED)
- chat_intent.py → followup() (contains; EXTRACTED)
- chat_intent.py → has() (contains; EXTRACTED)
- chat_intent.py → injection() (contains; EXTRACTED)
- chat_intent.py → local_intent() (contains; EXTRACTED)
- chat_intent.py → match_named_entities() (contains; EXTRACTED)
- chat_intent.py → non_assertive_compound() (contains; EXTRACTED)
- chat_intent.py → normalize() (contains; EXTRACTED)
- chat_intent.py → number() (contains; EXTRACTED)
- chat_intent.py → operation_event() (contains; EXTRACTED)
- chat_intent.py → operation_intent() (contains; EXTRACTED)
- chat_intent.py → OperationEvent (contains; EXTRACTED)
- blocked() → has() (calls; EXTRACTED)
- dates() → has() (calls; EXTRACTED)
- dates() → normalize() (calls; EXTRACTED)
- dates() → number() (calls; EXTRACTED)
- followup() → normalize() (calls; EXTRACTED)
- injection() → normalize() (calls; EXTRACTED)
- local_intent() → blocked() (calls; EXTRACTED)
- local_intent() → has() (calls; EXTRACTED)
- local_intent() → normalize() (calls; EXTRACTED)
- match_named_entities() → matches_name() (contains; EXTRACTED)
- match_named_entities() → normalize() (calls; EXTRACTED)
- matches_name() → normalize() (calls; EXTRACTED)
