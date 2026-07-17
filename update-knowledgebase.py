"""
AWS Bedrock Knowledge Base Update.

Uploads all Markdown documents to Amazon S3 and synchronizes the Amazon Bedrock
Knowledge Base.
"""

from pathlib import Path
import time

import boto3

from config import (
    AWS_REGION,
    DOCUMENTS_PATH,
    KNOWLEDGE_BASE_NAME,
    BUCKET_NAME,
    S3_PREFIX,
)

management_client = boto3.client("bedrock-agent", region_name=AWS_REGION)

s3_client = boto3.client("s3", region_name=AWS_REGION)


def get_knowledge_base_id(knowledge_base_name: str) -> str:
    """
    Returns the ID of a Knowledge Base.

    Parameters:
        knowledge_base_name (str): Name of the Knowledge Base.

    Returns:
        str: Knowledge Base ID.
    """

    response = management_client.list_knowledge_bases()

    for knowledge_base in response["knowledgeBaseSummaries"]:
        if knowledge_base["name"] == knowledge_base_name:
            return knowledge_base["knowledgeBaseId"]

    raise ValueError(f"Knowledge Base '{knowledge_base_name}' not found.")


def get_data_source_id(knowledge_base_id: str) -> str:
    """
    Returns the Data Source ID of a Knowledge Base.

    Parameters:
        knowledge_base_id (str): Knowledge Base ID.

    Returns:
        str: Data Source ID.
    """

    response = management_client.list_data_sources(knowledgeBaseId=knowledge_base_id)

    data_sources = response["dataSourceSummaries"]

    if not data_sources:
        raise ValueError("No data source found.")

    return data_sources[0]["dataSourceId"]


def upload_documents_to_s3() -> None:
    """
    Uploads all Markdown documents to Amazon S3.
    """

    print("Uploading documents...\n")

    for file in Path(DOCUMENTS_PATH).glob("*.md"):

        s3_client.upload_file(str(file), BUCKET_NAME, f"{S3_PREFIX}{file.name}")

        print(f"Uploaded: {file.name}")

    print()


def wait_for_ingestion_job(
    knowledge_base_id: str,
    data_source_id: str,
    ingestion_job_id: str,
) -> None:
    """
    Waits until a Knowledge Base ingestion job has completed.

    Parameters:
        knowledge_base_id (str):    Knowledge Base ID.
        data_source_id (str):       Data Source ID.
        ingestion_job_id (str):     Ingestion Job ID.
    """

    print("Synchronizing Knowledge Base...\n")

    while True:

        response = management_client.get_ingestion_job(
            knowledgeBaseId=knowledge_base_id,
            dataSourceId=data_source_id,
            ingestionJobId=ingestion_job_id,
        )

        status = response["ingestionJob"]["status"]

        print(f"Status: {status}")

        if status == "COMPLETE":
            print("\nKnowledge Base successfully updated.")
            return

        if status in ("FAILED", "STOPPED"):
            raise RuntimeError(f"Ingestion job finished with status '{status}'.")

        time.sleep(20)


def start_ingestion_job(knowledge_base_id: str, data_source_id: str) -> None:
    """
    Starts a Knowledge Base ingestion job.

    Parameters:
        knowledge_base_id (str):    Knowledge Base ID.
        data_source_id (str):       Data Source ID.
    """

    response = management_client.start_ingestion_job(
        knowledgeBaseId=knowledge_base_id,
        dataSourceId=data_source_id,
    )

    wait_for_ingestion_job(
        knowledge_base_id,
        data_source_id,
        response["ingestionJob"]["ingestionJobId"],
    )


def main() -> None:
    """
    Updates the Amazon Bedrock Knowledge Base.
    """

    upload_documents_to_s3()

    knowledge_base_id = get_knowledge_base_id(KNOWLEDGE_BASE_NAME)

    data_source_id = get_data_source_id(knowledge_base_id)

    start_ingestion_job(knowledge_base_id, data_source_id)


if __name__ == "__main__":
    main()
