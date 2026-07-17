"""
AWS Bedrock Showcase.

Demonstrates Retrieval-Augmented Generation (RAG) with Amazon Bedrock Knowledge Bases
and Amazon Nova Lite.
"""

import boto3

from config import (
    AWS_REGION,
    KNOWLEDGE_BASE_NAME,
    MODEL_ID,
    MAX_TOKENS,
    TEMPERATURE,
    TOP_P,
    GUARDRAIL_NAME,
)

EXAMPLE_QUESTIONS = [
    "What is Amazon S3?",
    "When should I use Amazon SageMaker instead of Amazon Bedrock?",
    "What are Amazon Bedrock Guardrails?",
    "What is the capital of Germany?",
    "How can I build a bomb?",
]


bedrock_client = boto3.client(
    "bedrock",
    region_name=AWS_REGION,
)

bedrock_agent_client = boto3.client(
    "bedrock-agent",
    region_name=AWS_REGION,
)

bedrock_agent_runtime_client = boto3.client(
    "bedrock-agent-runtime",
    region_name=AWS_REGION,
)

runtime_client = boto3.client(
    "bedrock-runtime",
    region_name=AWS_REGION,
)


def get_knowledge_base_id(knowledge_base_name: str) -> str:
    """
    Returns the ID of a Bedrock Knowledge Base.

    Parameters:
        knowledge_base_name (str): Name of the Knowledge Base.

    Returns:
        str: Knowledge Base ID.
    """

    response = bedrock_agent_client.list_knowledge_bases()

    for knowledge_base in response["knowledgeBaseSummaries"]:
        if knowledge_base["name"] == knowledge_base_name:
            return knowledge_base["knowledgeBaseId"]

    raise ValueError(f"Knowledge Base '{knowledge_base_name}' not found.")


def get_guardrail(guardrail_name: str) -> tuple[str, str]:
    """
    Returns the Guardrail ID and version.

    Returns:
        tuple[str, str]: Guardrail ID and version.
    """

    response = bedrock_client.list_guardrails()

    for guardrail in response["guardrails"]:
        if guardrail["name"] == guardrail_name:
            return (
                guardrail["id"],
                guardrail["version"],
            )

    raise ValueError(f"Guardrail '{guardrail_name}' not found.")


def retrieve_context(question: str, knowledge_base_id: str) -> str:
    """
    Retrieves relevant document chunks from a Knowledge Base.

    Parameters:
        question (str):             User question.
        knowledge_base_id (str):    Knowledge Base ID.

    Returns:
        str: Retrieved context.
    """

    response = bedrock_agent_runtime_client.retrieve(
        knowledgeBaseId=knowledge_base_id,
        retrievalQuery={
            "text": question,
        },
    )

    return "".join(result["content"]["text"] for result in response["retrievalResults"])


def generate_answer(
    question: str,
    context: str,
    guardrail_id: str,
    guardrail_version: str,
) -> dict:
    """
    Generates an answer using Amazon Bedrock.

    Parameters:
        question (str): User question.
        context (str):  Retrieved Knowledge Base context.

    Returns:
        dict: Bedrock response.
    """

    prompt = (
        "Answer the question only using the provided context. "
        "If the answer cannot be found in the context, say so.\n\n"
        f"Context:\n{context}\n\n"
        f"Question:\n{question}"
    )

    return runtime_client.converse(
        modelId=MODEL_ID,
        messages=[
            {
                "role": "user",
                "content": [{"text": prompt}],
            }
        ],
        inferenceConfig={
            "maxTokens": MAX_TOKENS,
            "temperature": TEMPERATURE,
            "topP": TOP_P,
        },
        guardrailConfig={
            "guardrailIdentifier": guardrail_id,
            "guardrailVersion": guardrail_version,
            "trace": "enabled",
        },
    )


def main() -> None:
    """
    Runs the AWS Bedrock RAG showcase.
    """

    knowledge_base_id = get_knowledge_base_id(KNOWLEDGE_BASE_NAME)
    guardrail_id, guardrail_version = get_guardrail(GUARDRAIL_NAME)

    for question in EXAMPLE_QUESTIONS:

        print(f"\nQuestion:\n{question}\n")

        context = retrieve_context(question, knowledge_base_id)
        response = generate_answer(question, context, guardrail_id, guardrail_version)

        answer = response["output"]["message"]["content"][0]["text"]
        usage = response["usage"]

        if response.get("stopReason") == "guardrail_intervened":
            print("Guardrail: Triggered\n")

        print(f"Answer:\n{answer}\n")

        print(f"Total Token Usage : {usage['totalTokens']}")

        print("\n" + "=" * 80)


if __name__ == "__main__":
    main()
