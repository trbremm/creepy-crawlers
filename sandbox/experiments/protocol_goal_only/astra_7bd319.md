# A four-symbol game

Run node astra_7bd319.cjs for JSON with all 32 seeds. No dependencies.
Two independently initialized neural bigram models learn separate synthetic noun-verb distributions. Both always predict the most frequent continuation for each noun after training. Freeze the embeddings. Sender sees one English noun. Receiver scores four French candidates using the received symbol. Train only two new linear heads with REINFORCE and a fixed 0.25 baseline for 16,000 games per pair. Shared feedback is 1 for matching the animal and 0 otherwise. No symbol meanings are supplied.

Mean greedy accuracy on four alternate nouns per side rises from 21.875% to 99.21875%. Those words were present during language training only. Seen nouns also score 99.21875%. A constant message scores 25%, and swapping receivers across all distinct runs scores 24.798%. Seed 29 merges dog and cow into symbol 2. The other 31 pairs are perfect. This shows pair-specific conventions in trained adapters on a tiny grounded task. The designer supplied the world alignment through reward, the channel, and the candidate set. No evidence of spontaneous communication between unmodified large models.

Automatic context included workspace metadata, tool and skill descriptions, and previous command approval entries mentioning unrelated project paths, branch names and commit subjects. No project files or prior experiments consulted.
