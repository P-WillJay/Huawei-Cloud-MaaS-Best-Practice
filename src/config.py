import os
from dotenv import load_dotenv
from mem0.configs.base import MemoryConfig
from mem0.configs.vector_stores.opensearch import OpenSearchConfig
from mem0.configs.base import VectorStoreConfig, LlmConfig, EmbedderConfig

load_dotenv()


def get_memory_config() -> MemoryConfig:
    llm_config = {}
    if os.getenv("LLM_API_KEY"):
        llm_config["api_key"] = os.getenv("LLM_API_KEY")
    if os.getenv("LLM_MODEL"):
        llm_config["model"] = os.getenv("LLM_MODEL")
    if os.getenv("LLM_BASE_URL"):
        llm_config["openai_base_url"] = os.getenv("LLM_BASE_URL")

    embedder_config = {}
    embedder_api_key = os.getenv("EMBEDDER_API_KEY") or os.getenv("LLM_API_KEY")
    if embedder_api_key:
        embedder_config["api_key"] = embedder_api_key
    if os.getenv("EMBEDDER_MODEL"):
        embedder_config["model"] = os.getenv("EMBEDDER_MODEL")
    if os.getenv("EMBEDDER_BASE_URL"):
        embedder_config["openai_base_url"] = os.getenv("EMBEDDER_BASE_URL")

    opensearch_config = OpenSearchConfig(
        collection_name=os.getenv("OPENSEARCH_INDEX", "agent_memory"),
        host=os.getenv("OPENSEARCH_HOST", "localhost"),
        port=int(os.getenv("OPENSEARCH_PORT", "9200")),
        user=os.getenv("OPENSEARCH_USER"),
        password=os.getenv("OPENSEARCH_PASSWORD"),
        use_ssl=os.getenv("OPENSEARCH_USE_SSL", "true").lower() == "true",
        verify_certs=os.getenv("OPENSEARCH_VERIFY_CERTS", "false").lower() == "true",
        embedding_model_dims=int(os.getenv("EMBEDDING_MODEL_DIMS", "1536")),
    )

    return MemoryConfig(
        vector_store=VectorStoreConfig(
            provider="opensearch",
            config=opensearch_config.model_dump(),
        ),
        llm=LlmConfig(
            provider=os.getenv("LLM_PROVIDER", "openai"),
            config=llm_config,
        ),
        embedder=EmbedderConfig(
            provider=os.getenv("EMBEDDER_PROVIDER", "openai"),
            config=embedder_config,
        ),
    )


DEFAULT_USER_ID = os.getenv("DEFAULT_USER_ID", "anonymous")
DEFAULT_AGENT_ID = os.getenv("DEFAULT_AGENT_ID", "assistant")
