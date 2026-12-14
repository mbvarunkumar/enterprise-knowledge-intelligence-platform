
import json
import pandas as pd

from pathlib import Path

from ragas import evaluate, EvaluationDataset
from ragas.metrics import ResponseRelevancy
from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper
from ragas.run_config import RunConfig

from app.generation.llm import get_llm
from app.embedding.embedding_model import get_embedding_model


BASE_DIR = Path(__file__).resolve().parent


def main():

    with open(
        BASE_DIR / "generated_samples.json",
        encoding="utf-8"
    ) as file:
        samples = json.load(file)

    dataset = EvaluationDataset.from_list(samples)

    results = evaluate(
        dataset=dataset,

        metrics=[
            ResponseRelevancy(strictness=1)
        ],

        llm=LangchainLLMWrapper(get_llm()),

        embeddings=LangchainEmbeddingsWrapper(
            get_embedding_model()
        ),

        run_config=RunConfig(
            timeout=120,
            max_workers=1,
            max_retries=2
        ),

        raise_exceptions=False
    )

    new_df = results.to_pandas()

    old_df = pd.read_csv(
        BASE_DIR / "results.csv"
    )

    if (
        len(old_df) != len(new_df)
        or old_df["user_input"].tolist()
        != new_df["user_input"].tolist()
    ):
        raise ValueError("Evaluation samples do not match.")

    old_df["answer_relevancy"] = (
        new_df["answer_relevancy"].to_numpy()
    )

    old_df.to_csv(
        BASE_DIR / "results.csv",
        index=False
    )

    print("\n========== FINAL RAGAS SCORES ==========")

    metrics = [
        "faithfulness",
        "answer_relevancy",
        "llm_context_precision_with_reference",
        "context_recall"
    ]

    for metric in metrics:

        score = old_df[metric].mean()
        valid = old_df[metric].notna().sum()

        print(
            f"{metric}: {score:.4f} "
            f"({valid}/{len(old_df)} valid)"
        )


if __name__ == "__main__":
    main()
