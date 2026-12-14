# Limits and next decisions

1. The model memorizes the last-digit mapping. The test split changes full operands, while sharing all its lookup rows with training. The separate challenge deliberately removes that overlap.
2. Three optimizer seeds share a single generated population. The exploratory row bootstrap is more informative about dependence than resampling repeated items. Neither captures variability over new training populations.
3. Candidate counts and update counts match. Different numbers of eligible pairs lead to different coverage. A useful follow-up would equalize sampling across rows with the same prior error status and test on a new population.
4. The digit vote is a self-consistency proxy. It cannot test model-judge prompts, reasoning quality, refusal behavior or token-length bias.
5. No public model ran. Hugging Face libraries and PyTorch were unavailable in this environment. The Qwen configuration is a data and budget proposal. Language-model training, adapter evaluation, GRPO and the independent PPO study require further work. No GPU time was consumed.
