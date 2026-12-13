## 2026-12-12 21:27 — Pascal director prediction for local relay compression


Director decision for one frozen relay_avg_s3 startup replay. Does broadening depend more on early or late nonlinear responses? Use quiet boundaries, pulses +/-1, paired half L1 shape error at row 16. Divide the incoming excursion around the matched quiet trace by 128 and multiply the outgoing excursion by 128 in rows 1-8, 9-16, all or none. Test both signs separately through the network. All should agree with rescaled +/-1/128 and none with +/-1 from pascal_quiet16.json. Check every arrival within 1e-10. The uniform rescaling is an algebraic check. Only the two partial interventions localize the effect.

Expect all to remove >90% of shape error. Expect late relief to leave less error as amplitude builds. If early relief wins by >0.01 investigate early rows first. A gap <=0.01 calls for a finer sweep. Report gain too, since early relief may increase later compression. No training or live body.
