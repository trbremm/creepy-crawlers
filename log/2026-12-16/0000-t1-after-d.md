# Where does recall go after D?

"Do it. Let him keep remembering and see where he goes after D."

Replay every joint chain exactly then allow 1,024 further uncued steps after the third successor. Report the 66 correct sequences separately. Test the final 128 continuous recurrent states against lags 1 to 64 (maximum Euclidean trace error <= 1e-7) and compare with nearest-content labels. I expect labels to exaggerate the number of cycles. Compare a true D launch with the naturally reached state, both with fixed links. Apply a 1e-8 perturbation toward the A trace separately. Measure raw projection strength before normalization, and compare the two orders from the exact same D. Silence, convergence and unresolved tails are all valid outcomes. No new learning, hardware or intervention in the baseline.
