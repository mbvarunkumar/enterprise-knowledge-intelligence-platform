
import json
import time

from pathlib import Path

from ragas import evaluate, EvaluationDataset

from ragas.metrics import (
    Faithfulness,
    ResponseRelevancy,
    LLMContextPrecisionWithReference,
    LLMContextRecall
)

from ragas.llms import LangchainLLMWrapper

from ragas.embeddings import (
    LangchainEmbeddingsWrapper
)

from ragas.run_config import RunConfig

from app.generation.answer_generator import (
    generate_answer
)

from app.generation.llm import get_llm

from app.embedding.embedding_model import (
    get_embedding_model
)

from app.security.access_control import (
    resolve_access
)


BASE_DIR = Path(__file__).resolve().parent

DATASET_PATH = BASE_DIR / "dataset.json"

RESULTS_PATH = BASE_DIR / "results.csv"

SAMPLES_PATH = BASE_DIR / "generated_samples.json"


def load_dataset():

    with open(
        DATASET_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


def prepare_evaluation_samples(dataset):

    samples = []

    total = len(dataset)

    for index, item in enumerate(
        dataset,
        start=1
    ):

        question = item["question"]

        print(f"\n[{index}/{total}] {question}")

        access_context = resolve_access(
            item["user_id"]
        )

        result = generate_answer(
            question=question,
            access_context=access_context,
            include_contexts=True
        )

        sample = {
            "user_input": question,

            "response": result["answer"],

            "retrieved_contexts":
                result["retrieved_contexts"],

            "reference": item["reference"]
        }

        samples.append(sample)

        print("Status:", result["status"])

        print(
            "Retrieved chunks:",
            result["retrieved_chunks"]
        )

        print(
            "Latency:",
            result["latency_seconds"]
        )

    return samples


def save_samples(samples):

    with open(
        SAMPLES_PATH,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            samples,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nEvaluation samples saved.")


def run_evaluation(samples):

    evaluation_dataset = (
        EvaluationDataset.from_list(samples)
    )

    evaluator_llm = LangchainLLMWrapper(
        get_llm()
    )

    evaluator_embeddings = (
        LangchainEmbeddingsWrapper(
            get_embedding_model()
        )
    )

    metrics = [

        Faithfulness(),

        ResponseRelevancy(strictness=1),

        LLMContextPrecisionWithReference(),

        LLMContextRecall()
    ]

    run_config = RunConfig(
        timeout=120,
        max_retries=3,
        max_wait=60,
        max_workers=1
    )

    results = evaluate(

        dataset=evaluation_dataset,

        metrics=metrics,

        llm=evaluator_llm,

        embeddings=evaluator_embeddings,

        run_config=run_config,

        raise_exceptions=False
    )

    return results


def save_results(results):

    dataframe = results.to_pandas()

    dataframe.to_csv(
        RESULTS_PATH,
        index=False,
        encoding="utf-8"
    )

    print("\nResults saved to:", RESULTS_PATH)

    print("\n========== METRIC SUMMARY ==========")

    metric_columns = [
        "faithfulness",
        "answer_relevancy",
        "llm_context_precision_with_reference",
        "context_recall"
    ]

    for metric in metric_columns:

        if metric in dataframe.columns:

            score = dataframe[metric].mean()

            valid_count = (
                dataframe[metric].notna().sum()
            )

            print(
                f"{metric}: {score:.4f} "
                f"({valid_count}/{len(dataframe)} valid)"
            )


def main():

    start_time = time.perf_counter()

    print("\n========== RAGAS EVALUATION ==========")

    dataset = load_dataset()

    print("Total questions:", len(dataset))

    samples = prepare_evaluation_samples(
        dataset
    )

    save_samples(samples)

    print("\nStarting RAGAS evaluation...")

    results = run_evaluation(samples)

    print("\nEvaluation results:")

    print(results)

    save_results(results)

    elapsed = time.perf_counter() - start_time

    print(
        f"\nTotal evaluation time: "
        f"{elapsed:.2f} seconds"
    )


if __name__ == "__main__":

    main()
