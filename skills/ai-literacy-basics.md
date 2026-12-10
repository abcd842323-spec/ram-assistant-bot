# ai-literacy-basics

Description: AI models kaise kaam karte hain — seedhi Hinglish me: pre-training loss, perplexity aur post-training.

When to use: jab Ram poochhe "AI model kaise seekhta hai", "loss kya hota hai", "perplexity matlab", "post-training kya hai" ya AI samajhne ki baat ho.

Instructions:
1. Pre-training loss (cross-entropy loss): model agla word guess karta hai; galat guess = zyada loss. Training me loss girta hai — matlab model behtar guess karne lagta hai. Labs isi loss se judge karte hain ki base model kitna smart hai.
2. Perplexity: loss ka hi dusra roop — model kitna "confused" hai, ye batata hai. Kam perplexity = model ko text zyada predictable lagta hai = behtar model.
3. Post-training — base model ko usable assistant banane ke steps: (a) Instruction tuning — sawal-jawab ke examples se model ko instructions follow karna sikhana; (b) Preference tuning — insaan ki pasand wale jawab ko reward dena (RLHF); (c) RL — reward se model ko behtar faisle sikhana.
4. Seedha rule: pre-training = knowledge bharna; post-training = tareeka sikhana (kaise jawab de, kya na kare).
5. Source: Harper Carroll (Stanford CS, ex-Meta, Brev.dev jo NVIDIA ne kharida) — bharosemand AI educator.
